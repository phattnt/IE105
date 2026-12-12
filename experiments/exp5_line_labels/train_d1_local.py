"""Train and evaluate D1 local-window ModernBERT verifier (smoke, train_valid, select_and_eval_test, eval_s1)."""
from __future__ import annotations

import argparse
import contextlib
import json
import math
import os
import random
import sys
import time
from pathlib import Path

import numpy as np

EXP5 = Path(__file__).resolve().parent
if str(EXP5) not in sys.path:
    sys.path.insert(0, str(EXP5))

import build_d1_windows as bd1  # noqa: E402
import eval_d1_report as ed1  # noqa: E402
from probe_llm_t1 import pair_effect  # noqa: E402

DEFAULT_MODEL = "answerdotai/ModernBERT-base"
PAIR_KINDS = ("real_pair", "sym_unrelated_guard", "partial_guard")
SINGLE_KINDS = ("rewrite_pos", "rewrite_neg", "benign_bg")
L4_CU_PER_HOUR = 1.94


def set_seed(seed: int) -> None:
    import torch

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def load_jsonl(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def load_baselines_json(path: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    obj = json.loads(path.read_text(encoding="utf-8"))
    return {
        k: (np.array(v["sv"], dtype=np.float64), np.array(v["sf"], dtype=np.float64))
        for k, v in obj.items()
    }


def make_verifier_model(model_name: str):
    import torch.nn as nn
    from transformers import AutoModel

    class LocalWindowVerifier(nn.Module):
        def __init__(self):
            super().__init__()
            try:
                self.enc = AutoModel.from_pretrained(model_name, reference_compile=False)
            except TypeError:
                self.enc = AutoModel.from_pretrained(model_name)
            h = self.enc.config.hidden_size
            self.drop = nn.Dropout(0.1)
            self.head = nn.Sequential(
                nn.Linear(h, h),
                nn.Tanh(),
                nn.Dropout(0.1),
                nn.Linear(h, 1),
            )

        def forward(self, input_ids, attention_mask):
            hs = self.enc(input_ids=input_ids, attention_mask=attention_mask).last_hidden_state
            m = attention_mask.unsqueeze(-1).to(hs.dtype)
            pooled = (hs * m).sum(dim=1) / m.sum(dim=1).clamp(min=1e-6)
            return self.head(self.drop(pooled.float())).squeeze(-1)

    return LocalWindowVerifier()


def _pad_id_batches(id_seqs: list[list[int]], pad_id: int, device):
    import torch

    max_l = max(len(x) for x in id_seqs)
    bsz = len(id_seqs)
    ids = torch.full((bsz, max_l), pad_id, dtype=torch.long)
    mask = torch.zeros((bsz, max_l), dtype=torch.long)
    for row_i, seq in enumerate(id_seqs):
        n = len(seq)
        ids[row_i, :n] = torch.tensor(seq, dtype=torch.long)
        mask[row_i, :n] = 1
    return ids.to(device, non_blocking=True), mask.to(device, non_blocking=True)


def chunk_by_max_tokens(items: list, len_fn, max_tokens: int) -> list[list]:
    """Split `items` into contiguous micro-batches with len(chunk) * max_len(chunk) <= max_tokens."""
    if not items:
        return []
    chunks: list[list] = []
    cur: list = []
    cur_max = 0
    for it in items:
        seq_len = max(1, int(len_fn(it)))
        nxt_max = seq_len if not cur else max(cur_max, seq_len)
        if cur and (len(cur) + 1) * nxt_max > max_tokens:
            chunks.append(cur)
            cur = [it]
            cur_max = seq_len
        else:
            cur.append(it)
            cur_max = nxt_max
    if cur:
        chunks.append(cur)
    return chunks


def _encode_unique(texts: list[str], tok, max_len: int) -> dict[str, list[int]]:
    cache: dict[str, list[int]] = {}
    uniq = sorted({t for t in texts})
    for i in range(0, len(uniq), 1024):
        chunk = uniq[i:i + 1024]
        enc = tok(chunk, truncation=True, max_length=max_len, add_special_tokens=True)
        for t, ids in zip(chunk, enc["input_ids"]):
            cache[t] = ids
    return cache


def score_unique_texts(
    model,
    tok,
    texts: list[str],
    max_len: int,
    eval_max_tokens: int,
    device,
    use_bf16: bool,
) -> dict[str, float]:
    import torch

    uniq = sorted({t for t in texts})
    if not uniq:
        return {}
    id_map = _encode_unique(uniq, tok, max_len)
    uniq.sort(key=lambda t: len(id_map[t]))
    micros = chunk_by_max_tokens(uniq, lambda t: len(id_map[t]), eval_max_tokens)
    pad_id = tok.pad_token_id if tok.pad_token_id is not None else 0
    scores: dict[str, float] = {}
    model.eval()
    amp_ctx = (
        torch.amp.autocast("cuda", dtype=torch.bfloat16)
        if (use_bf16 and device.type == "cuda")
        else contextlib.nullcontext()
    )
    with torch.inference_mode():
        for batch_txt in micros:
            batch_ids = [id_map[t] for t in batch_txt]
            ids, mask = _pad_id_batches(batch_ids, pad_id, device)
            with amp_ctx:
                logits = model(ids, mask)
            for t, val in zip(batch_txt, logits.float().cpu().tolist()):
                scores[t] = float(val)
    return scores


def aggregate_pair_scores(rows: list[dict], score_map: dict[str, float], key_v: str = "wins_v", key_f: str = "wins_f"):
    sv = np.array([max(score_map[w] for w in r[key_v]) for r in rows], dtype=np.float64)
    sf = np.array([max(score_map[w] for w in r[key_f]) for r in rows], dtype=np.float64)
    return sv, sf


def attach_valid_bg_from_5a(valid_rows: list[dict], valid_5a_path: Path, primevul_dir: Path, w: int) -> bool:
    """Attach `bg_wins_v` and `bg_wins_f` on valid using eval_pv1_best + NMS r=3 line scores."""
    import audit_d0_local as d0

    if not valid_5a_path or not valid_5a_path.exists() or not (primevul_dir / "primevul_valid_paired.jsonl").exists():
        return False
    raw_valid = d0.load_primevul_pairs(primevul_dir, "valid")
    sv_lines, sf_lines = d0.align_pair_line_scores(raw_valid, valid_5a_path, "eval_pv1_best(valid)", print)
    for idx_p, (r, pv_pair) in enumerate(zip(valid_rows, raw_valid)):
        sv_list = [(s[0], s[1]) for s in r["spans_v"]]
        sf_list = [(s[0], s[1]) for s in r["spans_f"]]
        r["bg_wins_v"] = bd1.build_bg_windows_from_lines(pv_pair["func_v"], sv_lines[idx_p], sv_list, w, max_k=bd1.BG_MAX_K)
        r["bg_wins_f"] = bd1.build_bg_windows_from_lines(pv_pair["func_f"], sf_lines[idx_p], sf_list, w, max_k=bd1.BG_MAX_K)
    return True


def train_one_w(
    w: int,
    data_dir: Path,
    out_dir: Path,
    ckpt_dir: Path,
    args,
    limit_pairs: int | None = None,
    epochs: int | None = None,
) -> dict:
    import torch
    import torch.nn.functional as F
    from transformers import AutoTokenizer

    set_seed(args.seed)
    t0 = time.time()
    out_dir.mkdir(parents=True, exist_ok=True)
    ckpt_dir.mkdir(parents=True, exist_ok=True)

    wdir = data_dir / f"w{w}"
    train_items = load_jsonl(wdir / "train_items.jsonl")
    valid_rows = load_jsonl(wdir / "valid_pairs.jsonl")

    if limit_pairs is not None:
        keep_ks = sorted({it["pair_k"] for it in train_items if it["kind"] == "real_pair"})[:limit_pairs]
        keep_set = set(keep_ks)
        train_items = [it for it in train_items if it.get("pair_k") in keep_set]
        valid_rows = valid_rows[:min(len(valid_rows), limit_pairs)]

    pairs_tr = [it for it in train_items if it["kind"] in PAIR_KINDS]
    singles_tr = [it for it in train_items if it["kind"] in SINGLE_KINDS]
    print(
        f"[train w={w} seed={args.seed}] pairs={len(pairs_tr)}, singles={len(singles_tr)}, valid={len(valid_rows)}",
        flush=True,
    )

    t_setup_start = time.time()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    use_bf16 = bool(args.bf16 and device.type == "cuda")
    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats(device)
    tok = AutoTokenizer.from_pretrained(args.model)
    pad_id = tok.pad_token_id if tok.pad_token_id is not None else 0

    all_tr_texts = [it["pos"] for it in pairs_tr] + [it["neg"] for it in pairs_tr] + [it["text"] for it in singles_tr]
    tr_id_cache = _encode_unique(all_tr_texts, tok, args.max_len)
    valid_texts = [wt for r in valid_rows for wt in (r["wins_v"] + r["wins_f"])]

    model = make_verifier_model(args.model).to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=args.weight_decay)

    n_epochs = epochs if epochs is not None else args.epochs
    steps_per_epoch = max(1, math.ceil(len(pairs_tr) / args.batch_pairs))
    total_steps = steps_per_epoch * n_epochs
    warmup_steps = max(1, int(0.10 * total_steps))

    def lr_lambda(step: int) -> float:
        if step < warmup_steps:
            return float(step + 1) / float(warmup_steps)
        prog = float(step - warmup_steps) / float(max(1, total_steps - warmup_steps))
        return max(0.0, 0.5 * (1.0 + math.cos(math.pi * prog)))

    sched = torch.optim.lr_scheduler.LambdaLR(opt, lr_lambda)
    rng = random.Random(args.seed + w * 13)
    eval_every_steps = max(1, int(round(steps_per_epoch * args.eval_every)))

    best_score = (-1e9, -1e9)
    log_path = out_dir / "train_log.jsonl"
    log_path.write_text("", encoding="utf-8")
    global_step = 0
    best_ckpt = ckpt_dir / "ckpt_best.pt"
    amp_ctx = (
        torch.amp.autocast("cuda", dtype=torch.bfloat16)
        if use_bf16
        else contextlib.nullcontext()
    )
    setup_s = time.time() - t_setup_start
    train_only_s = 0.0
    eval_valid_times: list[float] = []

    def _run_valid_eval(ep_frac: float, tr_loss_avg: float) -> tuple[float, float]:
        nonlocal best_score
        te0 = time.time()
        sm = score_unique_texts(model, tok, valid_texts, args.max_len, args.eval_max_tokens, device, use_bf16)
        sv, sf = aggregate_pair_scores(valid_rows, sm)
        net_v = ed1.quick_net_med(sv, sf)
        eff_v = pair_effect(sv, sf)
        cur = (net_v, float(eff_v["d"]))
        is_best = cur > best_score
        if is_best:
            best_score = cur
            torch.save({"model": model.state_dict(), "w": w, "seed": args.seed, "epoch": ep_frac}, best_ckpt)
        ev_s = time.time() - te0
        eval_valid_times.append(ev_s)
        rec = {
            "step": global_step,
            "epoch": round(ep_frac, 3),
            "train_loss": round(tr_loss_avg, 4),
            "valid_net_med": round(net_v, 3),
            "valid_d": round(float(eff_v["d"]), 4),
            "valid_d_z": round(float(eff_v["d_z"]), 4),
            "valid_rho": round(float(eff_v["rho"]), 4),
            "is_best": is_best,
            "eval_s": round(ev_s, 2),
            "elapsed_s": round(time.time() - t0, 1),
        }
        with log_path.open("a", encoding="utf-8") as lfh:
            lfh.write(json.dumps(rec) + "\n")
        print(
            f"[w={w} s={args.seed} step={global_step}/{total_steps} ep={ep_frac:.2f}] "
            f"loss={tr_loss_avg:.4f} valid Net@med={net_v:+.2f} d={eff_v['d']:+.3f} rho={eff_v['rho']:+.3f} "
            f"ev={ev_s:.1f}s {'*BEST*' if is_best else ''}",
            flush=True,
        )
        model.train()
        return net_v, float(eff_v["d"])

    # Bucketed single batches shuffled each epoch
    def _make_single_batches() -> list[list[dict]]:
        if not singles_tr:
            return []
        idx = list(range(len(singles_tr)))
        idx.sort(key=lambda i: len(tr_id_cache[singles_tr[i]["text"]]) + rng.randint(-64, 64))
        batches = [
            [singles_tr[j] for j in idx[k:k + args.batch_singles]]
            for k in range(0, len(idx), args.batch_singles)
        ]
        rng.shuffle(batches)
        return batches

    single_batches = _make_single_batches()
    s_ptr = 0

    def next_single_batch() -> list[dict]:
        nonlocal s_ptr, single_batches
        if not singles_tr:
            return []
        if s_ptr >= len(single_batches):
            single_batches = _make_single_batches()
            s_ptr = 0
        b = single_batches[s_ptr]
        s_ptr += 1
        return b

    windows_processed = 0
    for ep in range(n_epochs):
        pair_idx = list(range(len(pairs_tr)))
        pair_idx.sort(
            key=lambda i: max(len(tr_id_cache[pairs_tr[i]["pos"]]), len(tr_id_cache[pairs_tr[i]["neg"]]))
            + rng.randint(-64, 64)
        )
        pair_batches = [
            [pairs_tr[j] for j in pair_idx[k:k + args.batch_pairs]]
            for k in range(0, len(pair_idx), args.batch_pairs)
        ]
        rng.shuffle(pair_batches)
        running_loss = 0.0
        running_n = 0
        model.train()

        for step_in_ep, p_batch in enumerate(pair_batches):
            t_step0 = time.time()
            s_batch = next_single_batch()
            bp = len(p_batch)
            bs = len(s_batch)
            windows_processed += 2 * bp + bs

            p_sorted = sorted(p_batch, key=lambda it: max(len(tr_id_cache[it["pos"]]), len(tr_id_cache[it["neg"]])))
            pair_micros = chunk_by_max_tokens(
                p_sorted,
                lambda it: max(len(tr_id_cache[it["pos"]]), len(tr_id_cache[it["neg"]])),
                max(1, args.max_batch_tokens // 2),
            )
            s_sorted = sorted(s_batch, key=lambda it: len(tr_id_cache[it["text"]]))
            single_micros = chunk_by_max_tokens(
                s_sorted,
                lambda it: len(tr_id_cache[it["text"]]),
                args.max_batch_tokens,
            )

            opt.zero_grad(set_to_none=True)
            step_loss = 0.0
            for mb in pair_micros:
                m = len(mb)
                ids_p, mask_p = _pad_id_batches(
                    [tr_id_cache[it["pos"]] for it in mb] + [tr_id_cache[it["neg"]] for it in mb],
                    pad_id,
                    device,
                )
                with amp_ctx:
                    logits_p = model(ids_p, mask_p)
                    s_pos, s_neg = logits_p[:m], logits_p[m:]
                    l_pair = F.softplus(1.0 - (s_pos - s_neg)).mean() + 0.25 * (
                        F.binary_cross_entropy_with_logits(s_pos, torch.ones_like(s_pos))
                        + F.binary_cross_entropy_with_logits(s_neg, torch.zeros_like(s_neg))
                    )
                    loss_scaled = l_pair * (float(m) / float(bp))
                loss_scaled.backward()
                step_loss += float(loss_scaled.item())

            for mb in single_micros:
                m = len(mb)
                ids_s, mask_s = _pad_id_batches([tr_id_cache[it["text"]] for it in mb], pad_id, device)
                y_mb = torch.tensor([float(it["label"]) for it in mb], device=device, dtype=torch.float32)
                with amp_ctx:
                    s_sing = model(ids_s, mask_s)
                    l_sing = 0.5 * F.binary_cross_entropy_with_logits(s_sing, y_mb)
                    loss_scaled = l_sing * (float(m) / float(bs))
                loss_scaled.backward()
                step_loss += float(loss_scaled.item())

            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            sched.step()
            train_only_s += time.time() - t_step0

            global_step += 1
            running_loss += step_loss
            running_n += 1

            if (step_in_ep + 1) % eval_every_steps == 0 or (step_in_ep + 1) == len(pair_batches):
                ep_frac = ep + float(step_in_ep + 1) / float(len(pair_batches))
                _run_valid_eval(ep_frac, running_loss / max(running_n, 1))
                running_loss = 0.0
                running_n = 0

    elapsed = time.time() - t0
    if not best_ckpt.exists():
        torch.save({"model": model.state_dict(), "w": w, "seed": args.seed, "epoch": n_epochs}, best_ckpt)

    # Reload best checkpoint and write valid_scores.json (or smoke stats)
    st = torch.load(best_ckpt, map_location="cpu", weights_only=True)
    model.load_state_dict({k: v.float() for k, v in st["model"].items()})
    model.to(device).eval()

    sm_val = score_unique_texts(model, tok, valid_texts, args.max_len, args.eval_max_tokens, device, use_bf16)
    sv_val, sf_val = aggregate_pair_scores(valid_rows, sm_val)
    eff_val = pair_effect(sv_val, sf_val)
    net_val = ed1.quick_net_med(sv_val, sf_val)

    bg_val_diag = {}
    if args.valid_5a and os.path.exists(args.valid_5a) and limit_pairs is None:
        if attach_valid_bg_from_5a(valid_rows, Path(args.valid_5a), Path(args.primevul), w):
            bg_texts = [bw for r in valid_rows for bw in (r.get("bg_wins_v", []) + r.get("bg_wins_f", []))]
            sm_bg = score_unique_texts(model, tok, bg_texts, args.max_len, args.eval_max_tokens, device, use_bf16)
            merged_map = dict(sm_val, **sm_bg)
            for k_bg in (3, 5):
                b_sv = np.array([
                    max([merged_map[x] for x in (r["wins_v"] + r.get("bg_wins_v", [])[:k_bg])])
                    for r in valid_rows
                ], dtype=np.float64)
                b_sf = np.array([
                    max([merged_map[x] for x in (r["wins_f"] + r.get("bg_wins_f", [])[:k_bg])])
                    for r in valid_rows
                ], dtype=np.float64)
                b_eff = pair_effect(b_sv, b_sf)
                bg_val_diag[f"bg{k_bg}"] = {
                    "net_med": round(ed1.quick_net_med(b_sv, b_sf), 2),
                    "d": round(float(b_eff["d"]), 4),
                    "rho": round(float(b_eff["rho"]), 4),
                }

    peak_vram_mb = round(torch.cuda.max_memory_allocated(device) / 1e6, 1) if device.type == "cuda" else 0.0
    eval_valid_s = round(sum(eval_valid_times) / max(len(eval_valid_times), 1), 2)
    val_summary = {
        "w": w,
        "seed": args.seed,
        "elapsed_s": round(elapsed, 2),
        "setup_s": round(setup_s, 2),
        "train_only_s": round(train_only_s, 2),
        "eval_valid_s": eval_valid_s,
        "peak_vram_mb": peak_vram_mb,
        "windows_processed": windows_processed,
        "train_windows_per_sec": round(windows_processed / max(train_only_s, 1e-6), 2),
        "windows_per_sec": round(windows_processed / max(elapsed, 1e-6), 2),
        "best_epoch": st.get("epoch"),
        "net_med": round(net_val, 3),
        "net_med_exact": float(net_val),
        "effect": {k: round(float(v), 4) for k, v in eff_val.items()},
        "bg_valid": bg_val_diag,
        "sv": [round(float(x), 6) for x in sv_val],
        "sf": [round(float(x), 6) for x in sf_val],
    }
    (out_dir / "valid_scores.json").write_text(json.dumps(val_summary, indent=1), encoding="utf-8")
    return val_summary


def evaluate_model_on_test(
    w: int,
    seed_label: str,
    ckpt_path: Path,
    data_dir: Path,
    args,
) -> dict:
    """Evaluate a checkpoint ONCE on test (564 pairs + 3 fake guards + 20 rand seeds + K_bg=3,5) and post148."""
    import torch
    from transformers import AutoTokenizer

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    use_bf16 = bool(args.bf16 and device.type == "cuda")
    tok = AutoTokenizer.from_pretrained(args.model)
    model = make_verifier_model(args.model)
    st = torch.load(ckpt_path, map_location="cpu", weights_only=True)
    model.load_state_dict({k: v.float() for k, v in st["model"].items()})
    model.to(device).eval()

    wdir = data_dir / f"w{w}"
    test_rows = load_jsonl(wdir / "test_pairs.jsonl")
    post148_rows = load_jsonl(wdir / "post148_pairs.jsonl")
    test_baselines = load_baselines_json(wdir / "test_baselines.json")

    # Gather every unique window text across clean, 3 fake guards, bg5, 20 rand seeds, and post148
    all_texts: list[str] = []
    for r in test_rows:
        all_texts.extend(r["wins_v"])
        all_texts.extend(r["wins_f"])
        for tpl in ed1.FAKE_GUARD_TEMPLATES:
            all_texts.extend(r["fake_guards"][tpl]["wins_v"])
        all_texts.extend(r.get("bg_wins_v", []))
        all_texts.extend(r.get("bg_wins_f", []))

    # Reconstruct 20 random-position window texts per test pair
    rand_wins_by_seed: list[tuple[list[list[str]], list[list[str]]]] = []
    n_rand = len(test_rows[0]["rand_spans_v"]) if test_rows and "rand_spans_v" in test_rows[0] else 0
    split_v_cache = [r["func_v"].split("\n") for r in test_rows]
    split_f_cache = [r["func_f"].split("\n") for r in test_rows]
    for sd in range(n_rand):
        rv_all, rf_all = [], []
        for idx_p, r in enumerate(test_rows):
            wv = ["\n".join(split_v_cache[idx_p][sp[0]:sp[1]]) for sp in r["rand_spans_v"][sd]]
            wf = ["\n".join(split_f_cache[idx_p][sp[0]:sp[1]]) for sp in r["rand_spans_f"][sd]]
            rv_all.append(wv)
            rf_all.append(wf)
            all_texts.extend(wv)
            all_texts.extend(wf)
        rand_wins_by_seed.append((rv_all, rf_all))

    for r in post148_rows:
        all_texts.extend(r["wins_v"])
        all_texts.extend(r["wins_f"])

    t0 = time.time()
    smap = score_unique_texts(model, tok, all_texts, args.max_len, args.eval_max_tokens, device, use_bf16)
    print(f"[eval_test w={w} {seed_label}] scored {len(smap)} unique windows in {time.time() - t0:.1f}s", flush=True)

    sv_te, sf_te = aggregate_pair_scores(test_rows, smap)
    fg_scores = {}
    for tpl in ed1.FAKE_GUARD_TEMPLATES:
        fsv = np.array([max(smap[x] for x in r["fake_guards"][tpl]["wins_v"]) for r in test_rows], dtype=np.float64)
        fg_scores[tpl] = (fsv, sf_te)

    bg3_sv = np.array([max([smap[x] for x in (r["wins_v"] + r.get("bg_wins_v", [])[:3])]) for r in test_rows], dtype=np.float64)
    bg3_sf = np.array([max([smap[x] for x in (r["wins_f"] + r.get("bg_wins_f", [])[:3])]) for r in test_rows], dtype=np.float64)
    bg5_sv = np.array([max([smap[x] for x in (r["wins_v"] + r.get("bg_wins_v", [])[:5])]) for r in test_rows], dtype=np.float64)
    bg5_sf = np.array([max([smap[x] for x in (r["wins_f"] + r.get("bg_wins_f", [])[:5])]) for r in test_rows], dtype=np.float64)

    rand_scores_list = []
    for rv_all, rf_all in rand_wins_by_seed:
        rsv = np.array([max(smap[x] for x in wins) for wins in rv_all], dtype=np.float64)
        rsf = np.array([max(smap[x] for x in wins) for wins in rf_all], dtype=np.float64)
        rand_scores_list.append((rsv, rsf))

    sv_p148, sf_p148 = aggregate_pair_scores(post148_rows, smap)

    report = ed1.evaluate_d1_test_gates(
        sv_te, sf_te, test_rows, test_baselines,
        fg_scores=fg_scores,
        bg3_scores=(bg3_sv, bg3_sf),
        bg5_scores=(bg5_sv, bg5_sf),
        rand_scores_list=rand_scores_list,
        post148_scores=(sv_p148, sf_p148),
        post148_rows=post148_rows,
        seed=0,
        B=2000,
    )
    raw_scores = {
        "w": w,
        "seed": seed_label,
        "test": {"sv": [round(float(x), 6) for x in sv_te], "sf": [round(float(x), 6) for x in sf_te]},
        "post148": {"sv": [round(float(x), 6) for x in sv_p148], "sf": [round(float(x), 6) for x in sf_p148]},
    }
    return {"report": report, "raw_scores": raw_scores}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", required=True, choices=("smoke", "train_valid", "select_and_eval_test", "eval_s1"))
    ap.add_argument("--data", required=True, help="Path to d1_windows root directory containing w15, w21, w31")
    ap.add_argument("--w", type=int, default=None, choices=(15, 21, 31))
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--max_len", type=int, default=768)
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--limit_pairs", type=int, default=None)
    ap.add_argument("--batch_pairs", type=int, default=16)
    ap.add_argument("--batch_singles", type=int, default=16)
    ap.add_argument("--max_batch_tokens", type=int, default=8192)
    ap.add_argument("--eval_max_tokens", type=int, default=16384)
    ap.add_argument("--eval_every", type=float, default=0.5)
    ap.add_argument("--lr", type=float, default=3e-5)
    ap.add_argument("--weight_decay", type=float, default=0.01)
    ap.add_argument("--bf16", action="store_true")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--ckpt_dir", default=None)
    ap.add_argument("--valid_5a", default=None)
    ap.add_argument("--primevul", default="/content/exp5/primevul")
    ap.add_argument("--valid_runs", nargs="*", default=None, help="Output dirs for w15, w21, w31 valid runs")
    ap.add_argument("--ckpt_dirs", nargs="*", default=None, help="Checkpoint dirs matching w15, w21, w31")
    ap.add_argument("--s0_dir", default=None, help="Output dir from select_and_eval_test for eval_s1")
    ap.add_argument("--force", action="store_true", help="Run eval_s1 even if s0 did not pass all gates")
    args = ap.parse_args()

    data_dir = Path(args.data)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    ckpt_dir = Path(args.ckpt_dir) if args.ckpt_dir else (out_dir.parent / "tmp_ckpt" / out_dir.name)

    if args.mode == "smoke":
        w = args.w or 21
        limit = args.limit_pairs or 200
        sm = train_one_w(w, data_dir, out_dir, ckpt_dir, args, limit_pairs=limit, epochs=1)
        win_counts = {
            ww: sum(2 if it["kind"] in PAIR_KINDS else 1 for it in load_jsonl(data_dir / f"w{ww}" / "train_items.jsonl"))
            for ww in ed1.WINDOWS
        }
        tr_wps = sm["train_windows_per_sec"]
        eval_562_s = sm["eval_valid_s"] * (562.0 / max(1, limit))
        n_evals_per_w = math.ceil(args.epochs / args.eval_every)
        total_tr_wins_3w = sum(win_counts.values())
        est_s0_train_s = (total_tr_wins_3w * args.epochs) / max(1.0, tr_wps)
        est_s0_eval_s = 3 * n_evals_per_w * eval_562_s + 3 * sm["setup_s"] + 120.0
        est_min_s0_3w = (est_s0_train_s + est_s0_eval_s) / 60.0
        est_cu_s0_incl_valid5a = (est_min_s0_3w / 60.0) * L4_CU_PER_HOUR + 0.35

        est_s1_wins = win_counts[w]
        est_s1_s = (est_s1_wins * args.epochs) / max(1.0, tr_wps) + n_evals_per_w * eval_562_s + sm["setup_s"] + 120.0
        est_cu_s1_single_w = ((est_s1_s / 60.0) / 60.0) * L4_CU_PER_HOUR
        est_cu_total = est_cu_s0_incl_valid5a + est_cu_s1_single_w + 0.15
        smoke_rep = {
            "w": w,
            "limit_pairs": limit,
            "setup_s": sm["setup_s"],
            "train_only_s": sm["train_only_s"],
            "eval_valid_s": sm["eval_valid_s"],
            "peak_vram_mb": sm["peak_vram_mb"],
            "train_windows_per_sec": tr_wps,
            "est_min_s0_3w": round(est_min_s0_3w, 1),
            "est_cu_s0_incl_valid5a": round(est_cu_s0_incl_valid5a, 2),
            "est_cu_s1_single_w": round(est_cu_s1_single_w, 2),
            "est_cu_total": round(est_cu_total, 2),
            "est_cu_grand_total": round(est_cu_total + 0.19, 2),
        }
        (out_dir / "smoke_summary.json").write_text(json.dumps(smoke_rep, indent=1), encoding="utf-8")
        print(f"SMOKE_ESTIMATE: {json.dumps(smoke_rep)}", flush=True)
        print("D1_SMOKE_DONE", flush=True)
        return

    if args.mode == "train_valid":
        if args.w is None:
            raise SystemExit("--w is required for --mode train_valid")
        train_one_w(args.w, data_dir, out_dir, ckpt_dir, args)
        print(f"D1_TRAIN_VALID_DONE w={args.w} seed={args.seed}", flush=True)
        return

    if args.mode == "select_and_eval_test":
        valid_model_by_w = {}
        ckpt_by_w = {}
        run_dirs = args.valid_runs or [str(out_dir.parent / f"d1_w{w}_modernbert_s0") for w in ed1.WINDOWS]
        ckpt_dirs = args.ckpt_dirs or [str(out_dir.parent / "tmp_ckpt" / f"d1_w{w}_s0") for w in ed1.WINDOWS]
        for rd_str, cd_str in zip(run_dirs, ckpt_dirs):
            rd = Path(rd_str)
            vs = json.loads((rd / "valid_scores.json").read_text(encoding="utf-8"))
            w_val = int(vs["w"])
            valid_model_by_w[w_val] = vs
            ckpt_by_w[w_val] = Path(cd_str) / "ckpt_best.pt"

        valid_bl_by_w = {
            w_val: load_baselines_json(data_dir / f"w{w_val}" / "valid_baselines.json")
            for w_val in valid_model_by_w
        }
        selection = ed1.select_w_on_valid(valid_model_by_w, valid_bl_by_w)
        (out_dir / "selection_result.json").write_text(json.dumps(selection, indent=1), encoding="utf-8")

        if selection["stop_before_test"]:
            stop_md = [
                "# D1 Early Stop on `valid` (Close H7)",
                "",
                f"- **Reason:** {selection['reason']}",
                "- **Test split was NOT evaluated.**",
                "",
                json.dumps(selection["per_w"], indent=1),
            ]
            (out_dir / "d1_report.md").write_text("\n".join(stop_md) + "\n", encoding="utf-8")
            print("D1_VALID_STOP", flush=True)
            return

        w_star = int(selection["selected_w"])
        ev = evaluate_model_on_test(w_star, "s0", ckpt_by_w[w_star], data_dir, args)
        rep_s0 = ev["report"]
        (out_dir / "test_scores_s0.json").write_text(json.dumps(ev["raw_scores"], indent=1), encoding="utf-8")
        full_json = {"selected_w": w_star, "selection": selection, "s0": rep_s0}
        (out_dir / "d1_report.json").write_text(json.dumps(full_json, indent=1), encoding="utf-8")
        md = ed1.format_d1_report_md(w_star, selection, {"s0": rep_s0})
        (out_dir / "d1_report.md").write_text(md, encoding="utf-8")
        print(md, flush=True)
        print(f"D1_S0_DONE w={w_star} verdict={rep_s0['gates']['verdict']}", flush=True)
        return

    if args.mode == "eval_s1":
        if not args.s0_dir:
            raise SystemExit("--s0_dir is required for --mode eval_s1")
        s0_dir = Path(args.s0_dir)
        sel = json.loads((s0_dir / "selection_result.json").read_text(encoding="utf-8"))
        if sel["stop_before_test"]:
            raise SystemExit("s0 stopped on valid before test; cannot run s1")
        w_star = int(sel["selected_w"])
        if args.w is not None and args.w != w_star:
            raise SystemExit(f"--w={args.w} disagrees with s0 selected_w={w_star} (s1 must reuse s0's W)")
        s0_full = json.loads((s0_dir / "d1_report.json").read_text(encoding="utf-8"))
        rep_s0 = s0_full["s0"]
        if not args.force and not rep_s0["gates"]["all_gates_pass"]:
            (out_dir / "s1_skipped.json").write_text(
                json.dumps({"reason": "s0 did not pass all 5 test gates", "s0_verdict": rep_s0["gates"]["verdict"]}, indent=1),
                encoding="utf-8",
            )
            print(f"S0_DID_NOT_PASS_SKIPPING_S1 verdict={rep_s0['gates']['verdict']}", flush=True)
            return

        # Enforce seed=1 for second seed replication
        args.seed = 1 if args.seed == 0 else args.seed
        train_one_w(w_star, data_dir, out_dir, ckpt_dir, args)
        ev_s1 = evaluate_model_on_test(w_star, f"s{args.seed}", ckpt_dir / "ckpt_best.pt", data_dir, args)
        rep_s1 = ev_s1["report"]
        two = ed1.combine_two_seed_verdict(rep_s0, rep_s1)
        (out_dir / "test_scores_s1.json").write_text(json.dumps(ev_s1["raw_scores"], indent=1), encoding="utf-8")
        full_json = {"selected_w": w_star, "selection": sel, "s0": rep_s0, "s1": rep_s1, "two_seed": two}
        (out_dir / "d1_report.json").write_text(json.dumps(full_json, indent=1), encoding="utf-8")
        md = ed1.format_d1_report_md(w_star, sel, {"s0": rep_s0, f"s{args.seed}": rep_s1}, two_seed=two)
        (out_dir / "d1_report.md").write_text(md, encoding="utf-8")
        print(md, flush=True)
        print(f"D1_S1_DONE w={w_star} verdict={two['verdict']}", flush=True)


if __name__ == "__main__":
    main()
