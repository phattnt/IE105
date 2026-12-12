"""Roadmap step E1 (thu_nghiem/5m_qwen38_27b_khong_huan_luyen): zero-shot YES/NO log-odds of one open model per function
(Colab L4, vLLM offline).  Design fixed in 5m/README.md before any model output existed.

The model sees one function body and the question below, nothing else (no file name, CVE, commit, other version).
  direct: enable_thinking=False, temperature 0, one token, top-20 logprobs at the answer token.
  cot:    enable_thinking=True, reasoning_effort, think budget N tokens (temperature 0.6, top_p 0.95, top_k 20, seed);
          the reasoning is closed with </think> (or a forced close when the budget ran out), then top-20 logprobs of the
          first answer token are read greedily.
score = log P(YES) - log P(NO); P(YES) sums the top-20 tokens whose stripped upper-case text is YES (same for NO); a side
missing from the top 20 gets the 20th token's probability as an upper bound.

    python run_e1_qwen.py --functions upload/e1_functions.jsonl --out_prefix /content/exp5/e1_ --branches direct cot
        [--smoke_pairs 10]          -> <out_prefix><branch>_s<seed>/ (function_scores.jsonl, run_meta.json, thinking.jsonl)
"""
import argparse
import json
import math
import os
import time

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
from pathlib import Path

PROMPT = ("Here is a C/C++ function. You only see this function, not the rest of its project.\n\n"
          "```{lang}\n{func}\n```\n\n"
          "Does this function contain a security vulnerability? Answer with exactly one word: YES or NO.")
NORMAL_CLOSE = "\n</think>\n\n"
FORCE_CLOSE = "\n\nI have reached my thinking budget, so I will give the final answer now.\n</think>\n\n"
L4_CU_PER_HOUR = 2.73          # `colabctl usage` with one L4 assigned, 11/12/2026 (was 1.94 on 20/11)


def yes_no(top):
    """top: {token_id: Logprob} of one position -> probabilities and score."""
    py = pn = 0.0
    lps = []
    for lp in top.values():
        t = (lp.decoded_token or "").strip().upper()
        p = math.exp(lp.logprob)
        lps.append(lp.logprob)
        if t == "YES":
            py += p
        elif t == "NO":
            pn += p
    floor = math.exp(min(lps)) if lps else 1e-12
    score = math.log(py if py > 0 else floor) - math.log(pn if pn > 0 else floor)
    best = max(top.values(), key=lambda x: x.logprob) if top else None
    return {"p_yes": round(py, 6), "p_no": round(pn, 6), "score": round(score, 5), "yes_missing": py == 0,
            "no_missing": pn == 0, "top1": (best.decoded_token if best else None)}


def load_functions(path, smoke_pairs=None, only_set=None):
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    if only_set:
        rows = [r for r in rows if r["set"] in only_set]
    if smoke_pairs:                     # the first N main148 pairs in pair-id order: technical check only
        ids = sorted({r["pair_id"] for r in rows if r["set"] == "main148"})[:smoke_pairs]
        rows = [r for r in rows if r["pair_id"] in set(ids)]
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--functions", required=True)
    ap.add_argument("--out_prefix", required=True)
    ap.add_argument("--branches", nargs="+", choices=("direct", "cot"), required=True)
    ap.add_argument("--model", default="RedHatAI/Qwen3.8-27B-INT4")
    ap.add_argument("--max_model_len", type=int, default=8192)
    ap.add_argument("--gpu_mem", type=float, default=0.92)
    # on the 22 GiB L4 the 16.9 GiB of weights leave no KV block under gpu_memory_utilization (vLLM 0.35 reserves the
    # transient-activation pool first); vLLM's own hint for this model was 3.23 GiB, so ask for the KV cache directly
    # 3.0e9 loaded but the first prefill ran out of memory (GDN prefill activations): leave ~1.5 GiB for them
    ap.add_argument("--kv_cache_bytes", type=float, default=2.0e9, help="0 = use --gpu_mem instead")
    ap.add_argument("--max_num_batched_tokens", type=int, default=4096)
    ap.add_argument("--max_num_seqs", type=int, default=16)
    ap.add_argument("--think_budget", type=int, default=2048)
    ap.add_argument("--effort", default="medium")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--smoke_pairs", type=int, default=None)
    ap.add_argument("--sets", nargs="*", default=None, help="only these sets (main148, ext)")
    ap.add_argument("--cot_sets", nargs="*", default=None, help="the cot branch only on these sets (cost fallback)")
    ap.add_argument("--chunk", type=int, default=64, help="functions per generate call; results appended per chunk")
    ap.add_argument("--no_lm_only", action="store_true", help="load the vision tower too")
    a = ap.parse_args()

    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    import vllm

    rows = load_functions(a.functions, a.smoke_pairs, a.sets)
    print(f"E1 {a.branches}: {len(rows)} functions, model {a.model}, vllm {vllm.__version__}", flush=True)

    t_load = time.time()
    tok = AutoTokenizer.from_pretrained(a.model)
    kw = dict(model=a.model, max_model_len=a.max_model_len, gpu_memory_utilization=a.gpu_mem,
              max_num_seqs=a.max_num_seqs, max_num_batched_tokens=a.max_num_batched_tokens, kv_cache_dtype="fp8",
              limit_mm_per_prompt={"image": 0, "video": 0}, seed=a.seed)
    if not a.no_lm_only:
        kw["hf_overrides"] = {"language_model_only": True}
    if a.kv_cache_bytes:
        kw["kv_cache_memory_bytes"] = int(a.kv_cache_bytes)
    llm = LLM(**kw)
    load_s = round(time.time() - t_load, 1)
    print(f"LOADED in {load_s}s", flush=True)

    def chat(r, thinking):
        msgs = [{"role": "user", "content": PROMPT.format(lang=r["lang"], func=r["func"])}]
        extra = {"enable_thinking": thinking}
        if thinking:
            extra["reasoning_effort"] = a.effort
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, **extra)

    answer_sp = SamplingParams(max_tokens=1, temperature=0.0, logprobs=20)
    think_sp = SamplingParams(max_tokens=a.think_budget, temperature=0.6, top_p=0.95, top_k=20, seed=a.seed,
                              stop=["</think>"])
    keys = ("fid", "set", "pair_id", "version", "chars")
    for branch in a.branches:
        out = Path(f"{a.out_prefix}{branch}_s{a.seed}")
        out.mkdir(parents=True, exist_ok=True)
        todo = [r for r in rows if branch == "direct" or not a.cot_sets or r["set"] in a.cot_sets]
        done = set()
        if (out / "function_scores.jsonl").exists():        # resume: results are appended chunk by chunk
            done = {json.loads(l)["fid"] for l in open(out / "function_scores.jsonl", encoding="utf-8") if l.strip()}
        todo = [r for r in todo if r["fid"] not in done]
        print(f"{branch}: {len(done)} already scored, {len(todo)} to go", flush=True)
        t0 = time.time()
        for c0 in range(0, len(todo), a.chunk):
            chunk = todo[c0:c0 + a.chunk]
            recs, think_rows = [], []
            if branch == "direct":
                outs = llm.generate([chat(r, False) for r in chunk], answer_sp, use_tqdm=False)
                for r, o in zip(chunk, outs):
                    recs.append({k: r[k] for k in keys} | {"prompt_tokens": len(o.prompt_token_ids),
                                                           **yes_no(o.outputs[0].logprobs[0])})
            else:
                prompts = [chat(r, True) for r in chunk]
                th = llm.generate(prompts, think_sp, use_tqdm=False)
                closed = []
                for r, p_, o in zip(chunk, prompts, th):
                    c = o.outputs[0]
                    finished = c.finish_reason == "stop"
                    think_rows.append({"fid": r["fid"], "text": c.text, "tokens": len(c.token_ids), "finished": finished,
                                       "stop_reason": str(c.stop_reason)})
                    closed.append(p_ + c.text + (NORMAL_CLOSE if finished else FORCE_CLOSE))
                ans = llm.generate(closed, answer_sp, use_tqdm=False)
                for r, o, t in zip(chunk, ans, think_rows):
                    recs.append({k: r[k] for k in keys} | {"think_tokens": t["tokens"], "think_finished": t["finished"],
                                                           **yes_no(o.outputs[0].logprobs[0])})
                with open(out / "thinking.jsonl", "a", encoding="utf-8") as fh:
                    for t in think_rows:
                        fh.write(json.dumps(t, ensure_ascii=False) + "\n")
            with open(out / "function_scores.jsonl", "a", encoding="utf-8") as fh:
                for x in recs:
                    fh.write(json.dumps(x, ensure_ascii=False) + "\n")
            n = c0 + len(chunk)
            el = time.time() - t0
            print(f"{branch}: {n}/{len(todo)} in {el:.0f}s ({el / n:.2f} s/function, "
                  f"~{el / n * len(todo) / 3600 * L4_CU_PER_HOUR:.2f} CU for this pass on L4)", flush=True)
        gen_s = round(time.time() - t0, 1)

        recs = [json.loads(l) for l in open(out / "function_scores.jsonl", encoding="utf-8") if l.strip()]
        valid = sum((x["p_yes"] + x["p_no"]) >= 0.5 for x in recs)
        meta = {"branch": branch, "model": a.model, "vllm": vllm.__version__, "functions": len(recs),
                "smoke_pairs": a.smoke_pairs, "sets": a.sets, "cot_sets": a.cot_sets, "seed": a.seed,
                "think_budget": a.think_budget, "effort": a.effort if branch == "cot" else None,
                "lm_only": not a.no_lm_only, "kv_cache_bytes": a.kv_cache_bytes,
                "max_num_batched_tokens": a.max_num_batched_tokens, "max_num_seqs": a.max_num_seqs,
                "load_seconds": load_s, "gen_seconds_this_pass": gen_s, "functions_this_pass": len(todo),
                "valid_prob_share": round(100.0 * valid / max(len(recs), 1), 2),
                "yes_missing": sum(x["yes_missing"] for x in recs), "no_missing": sum(x["no_missing"] for x in recs),
                "top1_tokens": sorted({str(x["top1"]) for x in recs})[:20]}
        if branch == "cot":
            meta["think_forced_share"] = round(100.0 * sum(not x["think_finished"] for x in recs) / max(len(recs), 1), 2)
            meta["think_tokens_mean"] = round(sum(x["think_tokens"] for x in recs) / max(len(recs), 1), 1)
        if todo:
            meta["seconds_per_function"] = round(gen_s / len(todo), 3)
            meta["cu_per_100_functions_L4"] = round(meta["seconds_per_function"] * 100 / 3600 * L4_CU_PER_HOUR, 4)
        (out / "run_meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
        print("E1_META " + json.dumps(meta, ensure_ascii=False), flush=True)
    print("E1_DONE", flush=True)


if __name__ == "__main__":
    main()
