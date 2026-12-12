"""Task 2: Fast Head-Level Line Occlusion & Joint ModernBERT+Qwen Line Localization Eval.

Runs ONE forward pass per vulnerable test function through the fine-tuned Qwen2.5-Coder-7B
backbone to capture (H_mid, H_last), maps each source line to its token indices inside
the exact training prompt, and evaluates counterfactual line occlusion inside the tiny
classification head:

    Delta S(line_i) = S_head(H, mask) - S_head(H, mask \\ line_i)

Compares Qwen2.5-7B Head-Occlusion, Qwen2.5-7B Attention Weights, ModernBERT-base, and
their Z-score Line Fusion through the exact same NMS (r=3, trivial lines masked) and
longest/random controls from audit_gd0_cpu.
"""
from __future__ import annotations

import argparse
import bisect
import inspect
import json
import math
import os
import sys
import time

import numpy as np

EXP5 = os.path.dirname(os.path.abspath(__file__))
if EXP5 not in sys.path:
    sys.path.insert(0, EXP5)

from audit_gd0_cpu import N_RANDOM_SEEDS, load_jsonl, rank_subset  # noqa: E402
from eval_primevul import diff_flaw_lines_anchored  # noqa: E402
from probe_llm_t1 import PROBE_PREFIX, PROBE_SUFFIX, _layer_indices  # noqa: E402


MISSING_LINE_SCORE = -1e9
VALID_THRESHOLD = -1e8
FUSION_LAMBDAS = (0.15, 0.25, 0.35, 0.50)


def _line_char_intervals(func: str) -> list[tuple[int, int]]:
    """Half-open char intervals [start, end) per line (attaching trailing '\\n' to its line)."""
    lines = (func or "").split("\n")
    out = []
    pos = 0
    last_i = len(lines) - 1
    for i, line in enumerate(lines):
        end = pos + len(line) + (1 if i < last_i else 0)
        out.append((pos, end))
        pos = end
    return out


def build_probe_input_ids_with_line_spans(func: str, tok, max_len: int = 2048):
    """Tokenize `func` with PROBE wrapper and map each line index -> prompt token indices.

    Matches `build_probe_input_ids` prefix/suffix truncation behavior identically while using
    `return_offsets_mapping=True` on the code body so every non-empty token maps cleanly
    to all lines its character span overlaps.
    """
    prefix_ids = list(tok.encode(PROBE_PREFIX, add_special_tokens=True))
    suffix_ids = list(tok.encode(PROBE_SUFFIX, add_special_tokens=False))
    room = int(max_len) - len(prefix_ids) - len(suffix_ids)
    if room < 16:
        raise ValueError(f"max_len={max_len} too small for prompt wrapper ({len(prefix_ids)+len(suffix_ids)} tok)")

    body = func or ""
    enc = tok(body, add_special_tokens=False, return_offsets_mapping=True)
    raw_ids = list(enc["input_ids"])
    raw_offs = list(enc["offset_mapping"])
    cut = len(raw_ids) > room
    code_ids = raw_ids[:room]
    offsets = raw_offs[:room]

    intervals = _line_char_intervals(body)
    starts = [s for s, _ in intervals]
    n_lines = len(intervals)
    line_toks: list[list[int]] = [[] for _ in range(n_lines)]
    p_len = len(prefix_ids)

    for t, (cs, ce) in enumerate(offsets):
        if ce <= cs:
            continue
        i = max(0, bisect.bisect_right(starts, cs) - 1)
        tok_pos = p_len + t
        while i < n_lines and starts[i] < ce:
            _, le = intervals[i]
            if le > cs:
                line_toks[i].append(tok_pos)
            i += 1

    return prefix_ids + code_ids + suffix_ids, cut, line_toks


def _zscore_valid(arr: list[float]) -> dict[int, float]:
    valid = [(i, float(v)) for i, v in enumerate(arr) if v > VALID_THRESHOLD and math.isfinite(float(v))]
    if not valid:
        return {}
    vals = [v for _, v in valid]
    mean = sum(vals) / len(vals)
    var = sum((v - mean) ** 2 for v in vals) / len(vals)
    std = math.sqrt(var)
    if std < 1e-8:
        return {i: 0.0 for i, _ in valid}
    return {i: (v - mean) / std for i, v in valid}


def zscore_fuse_lines(scores_a: list[float], scores_b: list[float], lam: float) -> list[float]:
    """Per-function Z-score fusion of two line-score vectors, respecting -1e9 masked entries."""
    n = max(len(scores_a), len(scores_b))
    za = _zscore_valid(scores_a[:n])
    zb = _zscore_valid(scores_b[:n])
    out = []
    w_a = 1.0 - float(lam)
    w_b = float(lam)
    for i in range(n):
        in_a = i in za
        in_b = i in zb
        if in_a and in_b:
            out.append(w_a * za[i] + w_b * zb[i])
        elif in_a:
            out.append(za[i])
        elif in_b:
            out.append(zb[i])
        else:
            out.append(MISSING_LINE_SCORE)
    return out


def score_function_line_occlusion(head, h_mid, h_last, full_mask, line_token_indices, batch_lines: int = 32):
    """Compute baseline head score, per-line occlusion drops Delta S, and optional attn weights.

    Runs strictly on the classification head (zero backbone re-evaluations) in chunked
    inference batches with OOM chunk-shrinking for VRAM safety.
    """
    import torch

    sig_params = inspect.signature(head.forward).parameters
    supports_attn = "return_attn" in sig_params
    n_lines = len(line_token_indices)
    occ_scores = [MISSING_LINE_SCORE] * n_lines
    attn_scores = None

    with torch.inference_mode():
        if supports_attn:
            base_t, w_mid, w_last = head(h_mid, h_last, full_mask, return_attn=True)
            tok_attn = 0.5 * (w_mid[0].mean(dim=-1) + w_last[0].mean(dim=-1))
            attn_scores = [
                float(tok_attn[toks].sum().item()) if toks else MISSING_LINE_SCORE
                for toks in line_token_indices
            ]
        else:
            base_t = head(h_mid, h_last, full_mask)
        base_score = float(base_t[0].item())

        active = [(li, toks) for li, toks in enumerate(line_token_indices) if toks]
        seq_len = int(full_mask.shape[1])
        chunk = max(1, min(int(batch_lines), 32 if seq_len <= 1024 else 12))
        pos = 0
        while pos < len(active):
            end = min(pos + chunk, len(active))
            sub = active[pos:end]
            b = len(sub)
            try:
                occ_masks = full_mask.expand(b, -1).clone()
                for row_i, (_, toks) in enumerate(sub):
                    occ_masks[row_i, toks] = 0
                hm_b = h_mid.expand(b, -1, -1)
                hl_b = h_last.expand(b, -1, -1)
                logits = head(hm_b, hl_b, occ_masks)
                for row_i, (li, _) in enumerate(sub):
                    occ_scores[li] = round(base_score - float(logits[row_i].item()), 6)
                pos = end
            except RuntimeError as exc:
                if "out of memory" in str(exc).lower() and chunk > 1 and h_mid.is_cuda:
                    torch.cuda.empty_cache()
                    chunk = max(1, chunk // 2)
                else:
                    raise

    return base_score, occ_scores, attn_scores


def _load_t2_checkpoint(ckpt_dir: str, model_id: str):
    """Load base Qwen2.5-7B + saved PEFT adapter + trained head + mid-layer hook extractor."""
    import torch
    from peft import PeftModel
    from transformers import AutoModel, AutoTokenizer, BitsAndBytesConfig
    from train_lora_t2 import _find_decoder_layers, make_t2_head, t2_backbone_desc

    state_pt = os.path.join(ckpt_dir, "head_and_state.pt")
    adapter_dir = os.path.join(ckpt_dir, "adapter")
    if not os.path.exists(state_pt) or not os.path.isdir(adapter_dir):
        raise FileNotFoundError(f"Checkpoint missing head_and_state.pt or adapter/ in {ckpt_dir}")

    st = torch.load(state_pt, map_location="cuda", weights_only=False)
    head_arch = st.get("head_arch", "residual_linear")
    backbone_dtype = st.get("backbone_dtype", "bf16")
    print(
        f"[load] ckpt={ckpt_dir} backbone={t2_backbone_desc(backbone_dtype)} head_arch={head_arch} model={model_id}",
        flush=True,
    )

    tok = AutoTokenizer.from_pretrained(model_id, use_fast=True)
    tok.padding_side = "right"
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token

    if backbone_dtype == "nf4":
        bnb_cfg = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.bfloat16,
        )
        base_model = AutoModel.from_pretrained(
            model_id, quantization_config=bnb_cfg, torch_dtype=torch.bfloat16,
            device_map={"": 0}, attn_implementation="sdpa",
        )
    else:
        base_model = AutoModel.from_pretrained(
            model_id, torch_dtype=torch.bfloat16, device_map={"": 0}, attn_implementation="sdpa",
        )
    base_model.config.use_cache = False
    backbone = PeftModel.from_pretrained(base_model, adapter_dir)
    backbone.eval()

    num_layers = int(base_model.config.num_hidden_layers)
    hidden_size = int(base_model.config.hidden_size)
    mid_layer = _layer_indices(num_layers)[0]
    layers = _find_decoder_layers(backbone)

    hook_buf = {"mid": None}

    def _mid_hook(_mod, _inp, output):
        hook_buf["mid"] = output[0] if isinstance(output, tuple) else output

    handle = layers[mid_layer].register_forward_hook(_mid_hook)
    head = make_t2_head(head_arch, hidden_size).to("cuda")
    head.load_state_dict(st["head"])
    head.eval()
    return tok, backbone, head, hook_buf, handle, head_arch, backbone_dtype


def evaluate_line_methods(vul_rows: list[dict], scored_by_idx: dict[int, dict], fix_by_commit: dict[int, str],
                          include_group_info: bool = True):
    """Evaluate Qwen occlusion, Qwen attn, ModernBERT, fused rankings, and matched controls."""
    if include_group_info:
        import train_lines as tl
        hv_pv, nt_pv = tl.group_info(vul_rows)
    else:
        hv_pv = [[True] * r["n_lines"] for r in vul_rows]
        nt_pv = [r["chars"] // 4 for r in vul_rows]

    changed_idx = [i for i, r in enumerate(vul_rows) if r.get("flaw_lines")]
    add_only_idx = [i for i, r in enumerate(vul_rows) if not r.get("flaw_lines")]
    flaws_after = {
        r["idx"]: diff_flaw_lines_anchored(r["func"], fix_by_commit[r["idx"]], mode="after")
        for r in vul_rows if r["idx"] in fix_by_commit
    }

    has_attn = any(scored_by_idx[r["idx"]].get("attn_scores") is not None for r in vul_rows)
    has_mb = all(bool(r.get("line_scores")) for r in vul_rows)

    def _eval_subset(indices, custom_flaws=None):
        if not indices:
            return {"n_input": 0}
        base_rows = []
        sub_hv = [hv_pv[i] for i in indices]
        sub_nt = [nt_pv[i] for i in indices]
        for i in indices:
            rr = dict(vul_rows[i])
            if custom_flaws is not None:
                rr["flaw_lines"] = custom_flaws.get(rr["idx"], [])
            base_rows.append(rr)

        def _with_scores(score_fn):
            out_r = []
            for rr in base_rows:
                cp = dict(rr)
                cp["line_scores"] = score_fn(rr, scored_by_idx[rr["idx"]])
                out_r.append(cp)
            return out_r

        res = {
            "longest_nms_r3": rank_subset(base_rows, sub_hv, sub_nt, use_nms=True, nms_radius=3, control="longest"),
            "random_nms_r3": rank_subset(base_rows, sub_hv, sub_nt, use_nms=True, nms_radius=3, control="random"),
        }
        occ_rows = _with_scores(lambda rr, sc: sc["occ_scores"])
        res["qwen_occ_raw"] = rank_subset(occ_rows, sub_hv, sub_nt, use_nms=False)
        res["qwen_occ_nms_r3"] = rank_subset(occ_rows, sub_hv, sub_nt, use_nms=True, nms_radius=3)

        if has_attn:
            attn_rows = _with_scores(lambda rr, sc: sc["attn_scores"])
            res["qwen_attn_raw"] = rank_subset(attn_rows, sub_hv, sub_nt, use_nms=False)
            res["qwen_attn_nms_r3"] = rank_subset(attn_rows, sub_hv, sub_nt, use_nms=True, nms_radius=3)

        if has_mb:
            res["modernbert_raw"] = rank_subset(base_rows, sub_hv, sub_nt, use_nms=False)
            res["modernbert_nms_r3"] = rank_subset(base_rows, sub_hv, sub_nt, use_nms=True, nms_radius=3)
            for lam in FUSION_LAMBDAS:
                key = f"fusion_lam{int(round(lam * 100)):03d}_nms_r3"
                f_rows = _with_scores(
                    lambda rr, sc, l_val=lam: zscore_fuse_lines(rr["line_scores"], sc["occ_scores"], l_val)
                )
                res[key] = rank_subset(f_rows, sub_hv, sub_nt, use_nms=True, nms_radius=3)
        return res

    subsets = {
        "changed": _eval_subset(changed_idx),
        "add_only_after": _eval_subset(add_only_idx, flaws_after),
        "all_anchored_after": _eval_subset(list(range(len(vul_rows))), flaws_after),
    }
    return subsets


def format_line_occlusion_md(summary: dict) -> str:
    """Format side-by-side line localization table (Hunk±2 & Exact Top-k + Med IFA)."""
    lines = [
        "# Task 2 — Qwen2.5-Coder-7B Head-Level Line Occlusion & Joint Fusion Report",
        "",
        (
            f"- **Checkpoint:** `{summary['ckpt']}` (`{summary['backbone_dtype']}`, head=`{summary['head_arch']}`)"
        ),
        (
            f"- **Evaluated:** `{summary['n_scored']}` vulnerable PrimeVul test functions "
            f"(truncated `max_len={summary['max_len']}`: `{summary['n_cut']}/{summary['n_scored']}`, "
            f"elapsed `{summary['eval_secs']}s`, peak VRAM `{summary['peak_vram_gb']} GB`)"
        ),
    ]
    order_keys = [
        "longest_nms_r3", "random_nms_r3",
        "qwen_occ_raw", "qwen_occ_nms_r3",
        "qwen_attn_raw", "qwen_attn_nms_r3",
        "modernbert_raw", "modernbert_nms_r3",
        *(f"fusion_lam{int(round(l * 100)):03d}_nms_r3" for l in FUSION_LAMBDAS),
    ]
    for sub_name, sub_obj in summary["subsets"].items():
        lines.extend([
            "",
            f"## Subset: `{sub_name}`",
            "",
            "| Method | n | Exact T1 / T3 / T5 / T10 | Hunk±2 T1 / T3 / T5 / T10 | Med IFA (Ex / H2) | dH2@T3 vs Long | dH2@T3 vs MB |",
            "|---|---:|---|---|---|---|---:|---:|",
        ])
        ctrl = (sub_obj.get("longest_nms_r3") or {}).get("ALL")
        mb = (sub_obj.get("modernbert_nms_r3") or {}).get("ALL")
        for mname in order_keys:
            if mname not in sub_obj:
                continue
            a = sub_obj[mname].get("ALL")
            if not a:
                continue
            dl = f"{a['hunk2_top3'] - ctrl['hunk2_top3']:+.1f}" if ctrl else "—"
            dm = f"{a['hunk2_top3'] - mb['hunk2_top3']:+.1f}" if mb else "—"
            lines.append(
                f"| `{mname}` | {a['n']} | "
                f"{a['exact_top1']:.1f} / {a['exact_top3']:.1f} / {a['exact_top5']:.1f} / {a['exact_top10']:.1f} | "
                f"{a['hunk2_top1']:.1f} / {a['hunk2_top3']:.1f} / {a['hunk2_top5']:.1f} / {a['hunk2_top10']:.1f} | "
                f"{a['median_ifa_exact']:.0f} / {a['median_ifa_hunk2']:.0f} | {dl} | {dm} |"
            )
    lines.append(f"\n_Controls note: `random_nms_r3` is averaged over {N_RANDOM_SEEDS} seeds; `NMS r=3` suppresses trivial lines._")
    return "\n".join(lines) + "\n"


def run_eval(a):
    import torch

    os.makedirs(a.out, exist_ok=True)
    ts_rows = load_jsonl(a.test_scores)
    vul_rows = []
    for r in ts_rows:
        if r.get("target") == 1:
            rr = dict(r)
            rr["n_lines"] = rr["func"].count("\n") + 1
            rr["chars"] = len(rr["func"])
            vul_rows.append(rr)
    if a.limit > 0:
        vul_rows = vul_rows[:a.limit]

    paired = load_jsonl(os.path.join(a.primevul, "primevul_test_paired.jsonl"))
    fix_by_commit = {}
    for k in range(0, len(paired) - 1, 2):
        x, y = paired[k], paired[k + 1]
        if x.get("commit_id") == y.get("commit_id") and {x.get("target"), y.get("target")} == {0, 1}:
            v, f = (x, y) if x["target"] == 1 else (y, x)
            fix_by_commit[v["idx"]] = f["func"]

    tok, backbone, head, hook_buf, handle, head_arch, backbone_dtype = _load_t2_checkpoint(a.ckpt, a.model)
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    n_cut = 0
    scored_by_idx = {}
    scores_path = os.path.join(a.out, "qwen_line_occlusion_scores.jsonl")

    try:
        with open(scores_path, "w", encoding="utf-8") as out_fh:
            for pos, r in enumerate(vul_rows, start=1):
                ids, was_cut, line_toks = build_probe_input_ids_with_line_spans(r["func"], tok, max_len=a.max_len)
                n_cut += int(was_cut)
                inp = torch.tensor([ids], dtype=torch.long, device="cuda")
                msk = torch.ones_like(inp)
                hook_buf["mid"] = None
                with torch.inference_mode(), torch.amp.autocast("cuda", dtype=torch.bfloat16):
                    out = backbone(input_ids=inp, attention_mask=msk, use_cache=False)
                    h_last = out.last_hidden_state
                    h_mid = hook_buf["mid"]
                if h_mid is None:
                    raise RuntimeError("Mid-layer hook did not capture hidden state")

                base_score, occ_scores, attn_scores = score_function_line_occlusion(
                    head, h_mid, h_last, msk, line_toks, batch_lines=a.batch_lines,
                )
                rec = {
                    "idx": r["idx"],
                    "base_score": round(base_score, 6),
                    "n_lines": r["n_lines"],
                    "cut": bool(was_cut),
                    "occ_scores": occ_scores,
                    "attn_scores": attn_scores,
                }
                scored_by_idx[r["idx"]] = rec
                out_fh.write(json.dumps(rec) + "\n")

                if pos % 50 == 0 or pos == len(vul_rows):
                    el = max(time.time() - t0, 1e-6)
                    print(
                        f"[line_occ] {pos}/{len(vul_rows)} ({pos/el:.2f} fn/s) | "
                        f"peakVRAM {torch.cuda.max_memory_allocated()/1e9:.2f} GB",
                        flush=True,
                    )
    finally:
        handle.remove()

    eval_secs = round(time.time() - t0, 1)
    peak_vram_gb = round(torch.cuda.max_memory_allocated() / 1e9, 2)
    subsets = evaluate_line_methods(vul_rows, scored_by_idx, fix_by_commit, include_group_info=True)
    summary = {
        "ckpt": a.ckpt,
        "model": a.model,
        "head_arch": head_arch,
        "backbone_dtype": backbone_dtype,
        "max_len": a.max_len,
        "n_scored": len(vul_rows),
        "n_cut": n_cut,
        "eval_secs": eval_secs,
        "peak_vram_gb": peak_vram_gb,
        "subsets": subsets,
    }
    with open(os.path.join(a.out, "qwen_line_occlusion.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1)
    md = format_line_occlusion_md(summary)
    with open(os.path.join(a.out, "qwen_line_occlusion.md"), "w", encoding="utf-8") as fh:
        fh.write(md)
    print(md, flush=True)
    print("QWEN_LINE_OCCLUSION_DONE", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--primevul", required=True)
    ap.add_argument("--test_scores", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="Qwen/Qwen2.5-Coder-7B-Instruct")
    ap.add_argument("--max_len", type=int, default=2048)
    ap.add_argument("--batch_lines", type=int, default=32)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    run_eval(a)


if __name__ == "__main__":
    main()
