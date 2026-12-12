"""Roadmap step E4 (thu_nghiem/5o_sua_thu_roi_so): repair one function, then compare it with its own repair (Colab L4).

Step 1 (repair): no thinking, temperature 0, max tokens = tokens(function) + 512; the last code block is g(f).
Step 2 (compare): the E3 side-by-side prompt, no thinking, both orders (A = f, then A = g(f));
  s(f) = (raw[A = f] - raw[A = g(f)]) / 2  = how strongly the model says the ORIGINAL is the vulnerable one.
  g(f) equal to f ignoring whitespace, or no code block -> s(f) = -100 (nothing to fix).
Same engine settings as run_e1_qwen.py / run_e3_pairs.py.  Results are appended per chunk; a rerun skips finished ids.

    python run_e4_repair.py --functions upload/e4_functions.jsonl --out /content/exp5/e4_repair_s0 [--pilot_only]
"""
import argparse
import json
import math
import os
import re
import time
from pathlib import Path

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
L4_CU_PER_HOUR = 2.73
NO_FIX = -100.0
REPAIR = ("Here is a C/C++ function. You only see this function, not the rest of its project.\n\n"
          "```{lang}\n{func}\n```\n\n"
          "If this function contains a security vulnerability, rewrite it with the smallest change that fixes the vulnerability. "
          "If it contains no security vulnerability, return it exactly unchanged. "
          "Reply with only the complete function in one code block.")
COMPARE = ("Below are two versions of the same C/C++ function, labelled A and B. Exactly one of them contains a security "
           "vulnerability that the other version does not have.\n\n"
           "Version A:\n```{lang}\n{a}\n```\n\n"
           "Version B:\n```{lang}\n{b}\n```\n\n"
           "Which version contains the vulnerability? Answer with exactly one letter: A or B.")
BLOCK = re.compile(r"```[a-zA-Z+]*\n(.*?)```", re.S)


def ab(top):
    pa = pb = 0.0
    lps = []
    for lp in top.values():
        t = (lp.decoded_token or "").strip().upper()
        p = math.exp(lp.logprob)
        lps.append(lp.logprob)
        if t == "A":
            pa += p
        elif t == "B":
            pb += p
    floor = math.exp(min(lps)) if lps else 1e-12
    return pa, pb, math.log(pa or floor) - math.log(pb or floor)


def extract(text):
    blocks = BLOCK.findall(text)
    return blocks[-1].rstrip("\n") if blocks else None


def same(a, b):
    return re.sub(r"\s+", "", a) == re.sub(r"\s+", "", b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--functions", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="RedHatAI/Qwen3.8-27B-INT4")
    ap.add_argument("--max_model_len", type=int, default=16384)
    ap.add_argument("--kv_cache_bytes", type=float, default=2.0e9)
    ap.add_argument("--max_num_batched_tokens", type=int, default=4096)
    ap.add_argument("--max_num_seqs", type=int, default=16)
    ap.add_argument("--pilot_only", action="store_true")
    ap.add_argument("--chunk", type=int, default=64)
    a = ap.parse_args()

    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    import vllm

    rows = [json.loads(l) for l in open(a.functions, encoding="utf-8") if l.strip()]
    if a.pilot_only:
        rows = [r for r in rows if r["pilot"]]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    done = set()
    if (out / "scores.jsonl").exists():
        done = {json.loads(l)["fid"] for l in open(out / "scores.jsonl", encoding="utf-8") if l.strip()}
    todo = [r for r in rows if r["fid"] not in done]
    print(f"E4: {len(rows)} functions, {len(done)} done, {len(todo)} to go, vllm {vllm.__version__}", flush=True)
    t_load = time.time()
    tok = AutoTokenizer.from_pretrained(a.model)
    llm = LLM(model=a.model, max_model_len=a.max_model_len, max_num_seqs=a.max_num_seqs,
              max_num_batched_tokens=a.max_num_batched_tokens, kv_cache_dtype="fp8", kv_cache_memory_bytes=int(a.kv_cache_bytes),
              limit_mm_per_prompt={"image": 0, "video": 0}, hf_overrides={"language_model_only": True}, seed=0)
    print(f"LOADED in {time.time() - t_load:.1f}s", flush=True)
    chat = lambda text: tok.apply_chat_template([{"role": "user", "content": text}], tokenize=False,
                                                add_generation_prompt=True, enable_thinking=False)
    answer_sp = SamplingParams(max_tokens=1, temperature=0.0, logprobs=20)
    t0 = time.time()
    for c0 in range(0, len(todo), a.chunk):
        chunk = todo[c0:c0 + a.chunk]
        sps = [SamplingParams(max_tokens=len(tok(r["func"])["input_ids"]) + 512, temperature=0.0) for r in chunk]
        gens = llm.generate([chat(REPAIR.format(lang=r["lang"], func=r["func"])) for r in chunk], sps, use_tqdm=False)
        recs, cmp_prompts, cmp_idx = [], [], []
        for i, (r, g) in enumerate(zip(chunk, gens)):
            text = g.outputs[0].text
            fixed = extract(text)
            rec = {k: r[k] for k in ("fid", "set", "pair_id", "version", "chars", "pilot")}
            rec |= {"repair_tokens": len(g.outputs[0].token_ids), "repair_finish": g.outputs[0].finish_reason,
                    "extracted": fixed is not None, "changed": bool(fixed is not None and not same(fixed, r["func"]))}
            recs.append(rec)
            with open(out / "repairs.jsonl", "a", encoding="utf-8") as fh:
                fh.write(json.dumps({"fid": r["fid"], "raw_output": text, "repair": fixed}, ensure_ascii=False) + "\n")
            if rec["changed"]:
                for a_is_orig in (True, False):
                    a_, b_ = (r["func"], fixed) if a_is_orig else (fixed, r["func"])
                    cmp_prompts.append(chat(COMPARE.format(lang=r["lang"], a=a_, b=b_)))
                    cmp_idx.append((i, a_is_orig))
        if cmp_prompts:
            outs = llm.generate(cmp_prompts, answer_sp, use_tqdm=False)
            raw = {}
            for (i, a_is_orig), o in zip(cmp_idx, outs):
                pa, pb, d = ab(o.outputs[0].logprobs[0])
                raw[(i, a_is_orig)] = d
                recs[i].setdefault("valid", []).append((pa + pb) >= 0.5)
            for i, rec in enumerate(recs):
                if rec["changed"]:
                    rec["raw_orig_first"], rec["raw_repair_first"] = raw[(i, True)], raw[(i, False)]
                    rec["score"] = round((raw[(i, True)] - raw[(i, False)]) / 2, 5)
        for rec in recs:
            rec.setdefault("score", NO_FIX)
            rec["valid"] = all(rec.get("valid", [True]))
        with open(out / "scores.jsonl", "a", encoding="utf-8") as fh:
            for rec in recs:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        n = c0 + len(chunk)
        el = time.time() - t0
        print(f"E4: {n}/{len(todo)} in {el:.0f}s ({el / n:.2f} s/function, ~{el / n * len(todo) / 3600 * L4_CU_PER_HOUR:.2f} CU this pass)", flush=True)
    allr = [json.loads(l) for l in open(out / "scores.jsonl", encoding="utf-8") if l.strip()]
    meta = {"model": a.model, "vllm": vllm.__version__, "functions": len(allr), "pilot_only": a.pilot_only,
            "extracted_share": round(100 * sum(r["extracted"] for r in allr) / max(len(allr), 1), 2),
            "changed_share": round(100 * sum(r["changed"] for r in allr) / max(len(allr), 1), 2),
            "valid_compare_share": round(100 * sum(r["valid"] for r in allr if r["changed"]) / max(sum(r["changed"] for r in allr), 1), 2),
            "repair_hit_max_tokens": sum(r["repair_finish"] == "length" for r in allr),
            "gen_seconds_this_pass": round(time.time() - t0, 1), "functions_this_pass": len(todo)}
    if todo:
        meta["cu_per_100_functions_L4"] = round(meta["gen_seconds_this_pass"] / len(todo) * 100 / 3600 * L4_CU_PER_HOUR, 4)
    (out / "run_meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print("E4_META " + json.dumps(meta), flush=True)
    print("E4_DONE", flush=True)


if __name__ == "__main__":
    main()
