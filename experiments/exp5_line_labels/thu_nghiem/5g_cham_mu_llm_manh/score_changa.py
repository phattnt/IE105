"""Score Chặng A blind judge outputs across all 5 unconfounded arms (0 CU, pure stdlib).

Usage:
    python score_changa.py --out_dir changa_out --keys_dir changa_keys --report changa_report.txt
"""
import argparse
import glob
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))


def is_vuln(r):
    return str(r.get("verdict", "")).upper().startswith("VULN")


def pval(r):
    try:
        return float(r.get("p", 50))
    except Exception:
        return 50.0


def pair_stats(pairs, thr=None):
    n = len(pairs)
    c = {"PC": 0, "PV": 0, "PB": 0, "PR": 0}
    for rv, rf in pairs:
        a = is_vuln(rv) if thr is None else pval(rv) >= thr
        b = is_vuln(rf) if thr is None else pval(rf) >= thr
        c["PC" if a and not b else "PV" if a and b else "PB" if not a and not b else "PR"] += 1
    return {k: v / n * 100.0 for k, v in c.items()} if n else None


def net_of(pairs, thr=None):
    s = pair_stats(pairs, thr)
    return s["PC"] - s["PR"]


def rank_of(pairs):
    return sum(1.0 if pval(v) > pval(f) else (0.5 if pval(v) == pval(f) else 0.0) for v, f in pairs) / len(pairs) * 100.0


def boot(pairs, fn, rng, B=4000):
    vals = [fn([pairs[rng.randrange(len(pairs))] for _ in pairs]) for _ in range(B)]
    vals.sort()
    return vals[int(0.025 * B)], vals[int(0.975 * B)]


def boot_paired_delta(pairs_a, pairs_b, fn, rng, B=4000):
    assert len(pairs_a) == len(pairs_b)
    n = len(pairs_a)
    vals = []
    for _ in range(B):
        idx = [rng.randrange(n) for _ in range(n)]
        vals.append(fn([pairs_a[i] for i in idx]) - fn([pairs_b[i] for i in idx]))
    vals.sort()
    return vals[int(0.025 * B)], vals[int(0.975 * B)]


def load_arm_res(arm_dir, valid_ids):
    res = {}
    bad = 0
    for fp in sorted(glob.glob(os.path.join(arm_dir, "*.jsonl"))):
        with open(fp, encoding="utf-8") as fh:
            for line in fh:
                s = line.strip()
                if not s:
                    continue
                try:
                    obj = json.loads(s)
                except Exception:
                    bad += 1
                    continue
                if obj.get("id") in valid_ids:
                    res[obj["id"]] = obj
    return res, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out_dir", default=os.path.join(HERE, "changa_out"))
    ap.add_argument("--keys_dir", default=os.path.join(HERE, "changa_keys"))
    ap.add_argument("--report", default=os.path.join(HERE, "changa_report.txt"))
    a = ap.parse_args()

    arms = ("e5_post_code", "e5_post_ctx", "e7_post_code", "e7_post_ctx", "e7_post_fakectx")
    rng = random.Random(20261122)
    lines = ["# Chặng A: Strictly Unconfounded Blind Judge Results (ONLY Aug-Nov 2026 post, 9 funcs/batch)\n"]

    arm_pairs = {}
    for arm in arms:
        key_path = os.path.join(a.keys_dir, f"{arm}_key.json")
        arm_out = os.path.join(a.out_dir, arm)
        if not os.path.exists(key_path) or not os.path.isdir(arm_out):
            lines.append(f"[{arm}] MISSING key or output dir")
            continue
        key = json.load(open(key_path, encoding="utf-8"))
        items = key["items"]
        res, bad = load_arm_res(arm_out, items)
        by_sha = {}
        for fid, it in items.items():
            if fid in res:
                by_sha.setdefault(it["sha"], {})[it["target"]] = res[fid]
        shas = sorted(s for s, d in by_sha.items() if 1 in d and 0 in d)
        pairs = [(by_sha[s][1], by_sha[s][0]) for s in shas]
        arm_pairs[arm] = {s: (by_sha[s][1], by_sha[s][0]) for s in shas}

        s = pair_stats(pairs)
        net = s["PC"] - s["PR"]
        lo, hi = boot(pairs, net_of, rng)
        rk = rank_of(pairs)
        rlo, rhi = boot(pairs, rank_of, rng)
        fv = sum(1 for v, _ in pairs if is_vuln(v)) / len(pairs) * 100.0
        ff = sum(1 for _, f in pairs if is_vuln(f)) / len(pairs) * 100.0
        mpv = sum(pval(v) for v, _ in pairs) / len(pairs)
        mpf = sum(pval(f) for _, f in pairs) / len(pairs)
        nn = sum(
            1 for v, f in pairs for r in (v, f)
            if str(r.get("needs", "")).strip().lower() in ("none", "")
        ) / (2 * len(pairs)) * 100.0

        lines.append(
            f"## {arm}: {len(res)}/{len(items)} funcs, {len(pairs)} pairs (bad_lines={bad})"
        )
        lines.append(
            f"  verdict  : P-C {s['PC']:5.1f} | P-V {s['PV']:5.1f} | P-B {s['PB']:5.1f} | P-R {s['PR']:5.1f} | "
            f"Net {net:+5.1f}% [{lo:+5.1f}; {hi:+5.1f}]"
        )
        lines.append(
            f"  rank_acc : {rk:5.1f}% [{rlo:5.1f}; {rhi:5.1f}] | flag v={fv:4.1f}% f={ff:4.1f}% | "
            f"mean_p v={mpv:4.1f} f={mpf:4.1f} | needs=none {nn:4.1f}%"
        )
        sweeps = []
        for thr in (15, 20, 25, 30, 40, 50):
            st = pair_stats(pairs, thr=thr)
            sweeps.append(f">={thr}:{st['PC']-st['PR']:+5.1f}%")
        lines.append("  sweep    : " + " | ".join(sweeps) + "\n")

    lines.append("## Paired Bootstrap Contrasts (same pairs)")
    for label, arm_a, arm_b in (
        ("e5_post (ctx - code)", "e5_post_ctx", "e5_post_code"),
        ("e7_post (ctx - code)", "e7_post_ctx", "e7_post_code"),
        ("e7_post (ctx - fakectx)", "e7_post_ctx", "e7_post_fakectx"),
        ("e7_post (fakectx - code)", "e7_post_fakectx", "e7_post_code"),
    ):
        if arm_a in arm_pairs and arm_b in arm_pairs:
            shas = sorted(s for s in arm_pairs[arm_a] if s in arm_pairs[arm_b])
            pa = [arm_pairs[arm_a][s] for s in shas]
            pb = [arm_pairs[arm_b][s] for s in shas]
            dn = net_of(pa) - net_of(pb)
            dlo, dhi = boot_paired_delta(pa, pb, net_of, rng)
            dr = rank_of(pa) - rank_of(pb)
            rlo, rhi = boot_paired_delta(pa, pb, rank_of, rng)
            lines.append(
                f"  {label:28s} (n={len(shas)}): dNet={dn:+5.1f}% [{dlo:+5.1f}; {dhi:+5.1f}] | "
                f"dRank={dr:+5.1f}% [{rlo:+5.1f}; {rhi:+5.1f}]"
            )

    text = "\n".join(lines) + "\n"
    with open(a.report, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(text, flush=True)


if __name__ == "__main__":
    main()
