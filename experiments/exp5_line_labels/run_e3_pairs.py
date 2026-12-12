"""Roadmap step E3 (thu_nghiem/5n_so_cap_canh_nhau): ask Qwen3.8-27B INT4 which of two versions is vulnerable (Colab L4).

Same engine settings as run_e1_qwen.py (5m).  For each prompt: raw = log P(A) - log P(B) at the first answer token
(top-20; a missing side gets the 20th token's probability).  direct: no thinking, temperature 0.  cot: thinking with
a budget, reasoning_effort, temperature 0.6 / top_p 0.95 / top_k 20, seed; closed with </think> (or a forced close),
then the answer token is read greedily.  Results are appended per chunk; a rerun skips finished prompts.

    python run_e3_pairs.py --prompts upload/e3_prompts.jsonl --out_prefix /content/exp5/e3_ --branches direct cot [--smoke_pairs 10]
"""
import argparse
import json
import math
import os
import time
from pathlib import Path

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
NORMAL_CLOSE = "\n</think>\n\n"
FORCE_CLOSE = "\n\nI have reached my thinking budget, so I will give the final answer now.\n</think>\n\n"
# smoke 11/12: after thinking the model often opens with "**" or "Looking" (60% valid); this prefix makes the next
# token the letter.  Chosen on the validity check alone, before any accuracy was looked at (5n README).
ANSWER_PREFIX = "The vulnerable version is Version"
L4_CU_PER_HOUR = 2.73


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
    best = max(top.values(), key=lambda x: x.logprob) if top else None
    return {"p_a": round(pa, 6), "p_b": round(pb, 6), "raw": round(math.log(pa or floor) - math.log(pb or floor), 5),
            "top1": best.decoded_token if best else None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompts", required=True)
    ap.add_argument("--out_prefix", required=True)
    ap.add_argument("--branches", nargs="+", choices=("direct", "cot"), required=True)
    ap.add_argument("--model", default="RedHatAI/Qwen3.8-27B-INT4")
    ap.add_argument("--max_model_len", type=int, default=16384)
    ap.add_argument("--kv_cache_bytes", type=float, default=2.0e9)
    ap.add_argument("--max_num_batched_tokens", type=int, default=4096)
    ap.add_argument("--max_num_seqs", type=int, default=16)
    ap.add_argument("--think_budget", type=int, default=2048)
    ap.add_argument("--effort", default="medium")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--smoke_pairs", type=int, default=None, help="first N e7_post pair ids (sorted), technical check only")
    ap.add_argument("--direct_sources", nargs="*", default=None, help="cost fallback: only these sources for direct")
    ap.add_argument("--chunk", type=int, default=64)
    a = ap.parse_args()

    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    import vllm

    rows = [json.loads(l) for l in open(a.prompts, encoding="utf-8") if l.strip()]
    if a.smoke_pairs:
        keep = set(sorted({r["pair_id"] for r in rows if r["source"] == "e7_post"})[: a.smoke_pairs])
        rows = [r for r in rows if r["pair_id"] in keep]
    print(f"E3 {a.branches}: {len(rows)} prompts, vllm {vllm.__version__}", flush=True)
    t_load = time.time()
    tok = AutoTokenizer.from_pretrained(a.model)
    llm = LLM(model=a.model, max_model_len=a.max_model_len, max_num_seqs=a.max_num_seqs,
              max_num_batched_tokens=a.max_num_batched_tokens, kv_cache_dtype="fp8", kv_cache_memory_bytes=int(a.kv_cache_bytes),
              limit_mm_per_prompt={"image": 0, "video": 0}, hf_overrides={"language_model_only": True}, seed=a.seed)
    load_s = round(time.time() - t_load, 1)
    print(f"LOADED in {load_s}s", flush=True)

    def chat(text, thinking):
        extra = {"enable_thinking": thinking}
        if thinking:
            extra["reasoning_effort"] = a.effort
        return tok.apply_chat_template([{"role": "user", "content": text}], tokenize=False, add_generation_prompt=True, **extra)

    answer_sp = SamplingParams(max_tokens=1, temperature=0.0, logprobs=20)
    think_sp = SamplingParams(max_tokens=a.think_budget, temperature=0.6, top_p=0.95, top_k=20, seed=a.seed, stop=["</think>"])
    keys = ("qid", "pair_id", "set", "source", "a_is_vuln", "cv", "cf")
    for branch in a.branches:
        out = Path(f"{a.out_prefix}{branch}_s{a.seed}")
        out.mkdir(parents=True, exist_ok=True)
        todo = [r for r in rows if r["branch"] == branch and (branch != "direct" or not a.direct_sources or r["source"] in a.direct_sources)]
        done = set()
        if (out / "scores.jsonl").exists():
            done = {json.loads(l)["qid"] for l in open(out / "scores.jsonl", encoding="utf-8") if l.strip()}
        todo = [r for r in todo if r["qid"] not in done]
        print(f"{branch}: {len(done)} done, {len(todo)} to go", flush=True)
        t0 = time.time()
        for c0 in range(0, len(todo), a.chunk):
            chunk = todo[c0:c0 + a.chunk]
            recs, think_rows = [], []
            if branch == "direct":
                outs = llm.generate([chat(r["prompt"], False) for r in chunk], answer_sp, use_tqdm=False)
                for r, o in zip(chunk, outs):
                    recs.append({k: r[k] for k in keys} | {"prompt_tokens": len(o.prompt_token_ids), **ab(o.outputs[0].logprobs[0])})
            else:
                prompts = [chat(r["prompt"], True) for r in chunk]
                th = llm.generate(prompts, think_sp, use_tqdm=False)
                closed = []
                for r, p_, o in zip(chunk, prompts, th):
                    c = o.outputs[0]
                    fin = c.finish_reason == "stop"
                    think_rows.append({"qid": r["qid"], "text": c.text, "tokens": len(c.token_ids), "finished": fin})
                    closed.append(p_ + c.text + (NORMAL_CLOSE if fin else FORCE_CLOSE) + ANSWER_PREFIX)
                ans = llm.generate(closed, answer_sp, use_tqdm=False)
                for r, o, t in zip(chunk, ans, think_rows):
                    recs.append({k: r[k] for k in keys} | {"think_tokens": t["tokens"], "think_finished": t["finished"],
                                                           **ab(o.outputs[0].logprobs[0])})
                with open(out / "thinking.jsonl", "a", encoding="utf-8") as fh:
                    for t in think_rows:
                        fh.write(json.dumps(t, ensure_ascii=False) + "\n")
            with open(out / "scores.jsonl", "a", encoding="utf-8") as fh:
                for x in recs:
                    fh.write(json.dumps(x, ensure_ascii=False) + "\n")
            n = c0 + len(chunk)
            el = time.time() - t0
            print(f"{branch}: {n}/{len(todo)} in {el:.0f}s ({el / n:.2f} s/prompt, ~{el / n * len(todo) / 3600 * L4_CU_PER_HOUR:.2f} CU this pass)", flush=True)
        recs = [json.loads(l) for l in open(out / "scores.jsonl", encoding="utf-8") if l.strip()]
        meta = {"branch": branch, "model": a.model, "vllm": vllm.__version__, "prompts": len(recs), "seed": a.seed,
                "smoke_pairs": a.smoke_pairs, "effort": a.effort if branch == "cot" else None, "think_budget": a.think_budget,
                "max_model_len": a.max_model_len, "load_seconds": load_s, "gen_seconds_this_pass": round(time.time() - t0, 1),
                "prompts_this_pass": len(todo),
                "valid_prob_share": round(100.0 * sum((x["p_a"] + x["p_b"]) >= 0.5 for x in recs) / max(len(recs), 1), 2),
                "top1_tokens": sorted({str(x["top1"]) for x in recs})[:20]}
        if branch == "cot" and recs:
            meta["think_forced_share"] = round(100.0 * sum(not x["think_finished"] for x in recs) / len(recs), 2)
            meta["think_tokens_mean"] = round(sum(x["think_tokens"] for x in recs) / len(recs), 1)
        if todo:
            meta["seconds_per_prompt"] = round(meta["gen_seconds_this_pass"] / len(todo), 3)
            meta["cu_per_100_prompts_L4"] = round(meta["seconds_per_prompt"] * 100 / 3600 * L4_CU_PER_HOUR, 4)
        (out / "run_meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
        print("E3_META " + json.dumps(meta, ensure_ascii=False), flush=True)
    print("E3_DONE", flush=True)


if __name__ == "__main__":
    main()
