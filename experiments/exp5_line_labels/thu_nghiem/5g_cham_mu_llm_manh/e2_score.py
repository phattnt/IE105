"""E2: chấm điểm phép thử "giám khảo mù cặp".

    python thu_nghiem/5g_cham_mu_llm_manh/e2_score.py --out_dir <thư mục chứa <arm>_<model>_Bnn.jsonl>

Đọc khoá `e2_key.json`, in bảng theo (arm, model): P-C/P-V/P-B/P-R theo phán quyết, Net + CI95 bootstrap,
rank theo xác suất p, Net tại trung vị p, phân tầng, tỉ lệ "nhận ra", tự đánh giá "needs", và so với các nhánh
đã lưu của dự án trên CÙNG các cặp.  Chỉ dùng thư viện chuẩn.
"""
import argparse
import difflib
import glob
import json
import os
import random
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # experiments/exp5_line_labels
sys.path.insert(0, ROOT)
import paths  # noqa: E402  (run name -> thu_nghiem/<experiment>/results)

SAVED = [
    ("q25_probe_std", "gd3_1_probe_qwen25_7b/scores/probe_std"),
    ("q25_probe_lenorth", "gd3_1_probe_qwen25_7b/scores/probe_len_orth"),
    ("q25_zero_shot", "gd3_1_probe_qwen25_7b/scores/zero_shot_yesno"),
    ("q35_plain", "llm_full_a100/scores/plain"),
    ("q35_audit", "llm_full_a100/scores/audit"),
    ("q35_ctx_real", "llm_ctx_test/scores/audit_ctx"),
    ("openvul_plain", "openvul_test/scores/plain"),
    ("length_only", "gd3_1_probe_qwen25_7b/scores/length_only"),
]


def load_jsonl(p):
    with open(p, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def read_judge_file(p):
    """Đọc JSONL của giám khảo, chịu được dòng rác / khối ```."""
    out = []
    with open(p, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip().rstrip(",")
            if not line.startswith("{"):
                continue
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


def quad(fv, ff):
    return "C" if (fv and not ff) else "V" if (fv and ff) else "B" if (not fv and not ff) else "R"


def boot(vals, B=4000, seed=0):
    rng = random.Random(seed)
    n = len(vals)
    if n == 0:
        return (float("nan"), float("nan"))
    ms = sorted(sum(vals[rng.randrange(n)] for _ in range(n)) / n for _ in range(B))
    return ms[int(0.025 * B)], ms[int(0.975 * B) - 1]


def fmt_quads(qs):
    n = len(qs)
    if n == 0:
        return "n=0"
    c = {k: 100.0 * sum(1 for q in qs if q == k) / n for k in "CVBR"}
    netv = [100.0 * ((q == "C") - (q == "R")) for q in qs]
    lo, hi = boot(netv)
    return (f"n={n:3d} | P-C {c['C']:5.1f} P-V {c['V']:5.1f} P-B {c['B']:5.1f} P-R {c['R']:5.1f} | "
            f"Net {c['C'] - c['R']:+6.1f} [{lo:+.1f};{hi:+.1f}]")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out_dir", required=True)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    key = json.load(open(os.path.join(HERE, "e2_key.json"), encoding="utf-8"))
    pairs = key["pairs"]
    rows = {r["idx"]: r for r in load_jsonl(os.path.join(ROOT, "inputs", "pv_test_pairs.jsonl"))}

    runs = {}
    for p in sorted(glob.glob(os.path.join(a.out_dir, "*.jsonl"))):
        m = re.match(r"^(code|hint|ctx)_([a-z0-9]+)_B(\d+)\.jsonl$", os.path.basename(p))
        if not m:
            continue
        runs.setdefault((m.group(1), m.group(2)), []).extend(read_judge_file(p))

    judged = {}
    for (arm, model), recs in sorted(runs.items()):
        items = key["arms"][arm]["items"]
        got = {}
        for r in recs:
            i = str(r.get("id", "")).strip()
            if i in items:
                got[i] = r
        missing = [i for i in items if i not in got]
        n_pairs = key["arms"][arm]["n_pairs"]
        print(f"\n################ arm={arm} model={model}: {len(got)}/{len(items)} hàm có phán quyết; thiếu {len(missing)}")
        if missing:
            miss_b = sorted({items[i]["batch"] for i in missing})
            print("   thiếu ở lô:", ", ".join(miss_b))
        by_pair = {}
        for i, r in got.items():
            it = items[i]
            v = str(r.get("verdict", "")).upper().startswith("VULN")
            try:
                pr = float(r.get("p", 50))
            except (TypeError, ValueError):
                pr = 50.0
            by_pair.setdefault(it["pair_rank"], {})[it["target"]] = {"flag": v, "p": pr, "rec": r, "idx": it["idx"]}
        full = {k: d for k, d in by_pair.items() if 0 in d and 1 in d}
        ks = sorted(full)
        if not ks:
            continue
        allp = [d[t]["p"] for d in full.values() for t in (0, 1)]
        med = statistics.median(allp)
        flag_rate = 100.0 * sum(d[t]["flag"] for d in full.values() for t in (0, 1)) / (2 * len(full))
        print(f"   cặp đủ hai bản: {len(ks)}/{n_pairs}; tỉ lệ gắn cờ {flag_rate:.1f}%; trung vị p = {med}")
        q0 = {k: quad(full[k][1]["flag"], full[k][0]["flag"]) for k in ks}
        qm = {k: quad(full[k][1]["p"] > med, full[k][0]["p"] > med) for k in ks}
        rk = {k: (1.0 if full[k][1]["p"] > full[k][0]["p"] else 0.5 if full[k][1]["p"] == full[k][0]["p"] else 0.0) for k in ks}
        ties = 100.0 * sum(1 for k in ks if rk[k] == 0.5) / len(ks)
        lo, hi = boot([100.0 * rk[k] for k in ks])
        print("   phán quyết     : " + fmt_quads([q0[k] for k in ks]))
        print("   ngưỡng trung vị: " + fmt_quads([qm[k] for k in ks]))
        print(f"   rank theo p    : {100.0 * statistics.mean(rk.values()):.1f} [{lo:.1f};{hi:.1f}]  (hoà {ties:.1f}%)")
        judged[(arm, model)] = {"q0": q0, "qm": qm, "rk": rk, "full": full}

        def strat(label, fn):
            groups = {}
            for k in ks:
                g = fn(pairs[k])
                if g is not None:
                    groups.setdefault(g, []).append(k)
            for g in sorted(groups, key=str):
                sel = groups[g]
                print(f"      {label}={g}: " + fmt_quads([q0[k] for k in sel]) + f" | rank {100.0 * statistics.mean(rk[k] for k in sel):.1f}")

        print("   -- theo tầng (phán quyết) --")
        strat("tax", lambda pr: pr["tax"])
        strat("manual", lambda pr: pr["manual"])
        strat("kind", lambda pr: pr["kind"])
        strat("fix_dài_hơn", lambda pr: pr["chars_f"] > pr["chars_v"])

        # tự khai: nhận ra / cần thông tin ngoài
        def rec_of(k):
            return [str(full[k][t]["rec"].get("recognized", "no")).lower() for t in (1, 0)]

        def needs_none(k, t):
            return str(full[k][t]["rec"].get("needs", "")).strip().lower() in ("none", "", "n/a")

        cve = [k for k in ks if "cve" in rec_of(k)]
        proj = [k for k in ks if "cve" not in rec_of(k) and "project" in rec_of(k)]
        none = [k for k in ks if all(x == "no" for x in rec_of(k))]
        print(f"   -- tự khai 'recognized': cve {len(cve)}, project {len(proj)}, no {len(none)} --")
        for lab, sel in (("recognized=cve", cve), ("recognized=project", proj), ("recognized=no", none)):
            if sel:
                print(f"      {lab}: " + fmt_quads([q0[k] for k in sel]) + f" | rank {100.0 * statistics.mean(rk[k] for k in sel):.1f}")
        both_local = [k for k in ks if needs_none(k, 0) and needs_none(k, 1)]
        v_local = [k for k in ks if needs_none(k, 1)]
        n_fun_local = sum(needs_none(k, t) for k in ks for t in (0, 1))
        print(f"   -- tự khai 'needs': {100.0 * n_fun_local / (2 * len(ks)):.1f}% số hàm 'none' (quyết định được tại chỗ) --")
        for lab, sel in (("needs=none cả hai bản", both_local), ("needs=none ở bản lỗi", v_local),
                         ("needs≠none ở bản lỗi", [k for k in ks if k not in v_local])):
            if sel:
                print(f"      {lab}: " + fmt_quads([q0[k] for k in sel]) + f" | rank {100.0 * statistics.mean(rk[k] for k in sel):.1f}")

        # định vị: dòng nghi nhất có rơi vào vùng bản vá đụng tới (+-2) ở bản lỗi được gắn cờ?
        hit = tot = 0
        for k in ks:
            d = full[k][1]
            if not d["flag"]:
                continue
            pr = pairs[k]
            lv = rows[pr["v_idx"]]["func"].split("\n")
            lf = rows[pr["f_idx"]]["func"].split("\n")
            sm = difflib.SequenceMatcher(None, [x.strip() for x in lv], [x.strip() for x in lf], autojunk=False)
            reg = set()
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if tag != "equal":
                    reg.update(range(i1, i2) if i2 > i1 else [i1 - 1, i1])
            try:
                ln = int(d["rec"].get("line", 0)) - 1
            except (TypeError, ValueError):
                ln = -99
            tot += 1
            hit += any(abs(ln - x) <= 2 for x in reg)
        if tot:
            print(f"   -- định vị: trong {tot} bản lỗi bị gắn cờ, dòng nghi nhất nằm trong vùng bản vá ±2: {100.0 * hit / tot:.1f}% --")
            c_hit = c_tot = 0
            for k in ks:
                if q0[k] != "C":
                    continue
                d = full[k][1]
                pr = pairs[k]
                lv = rows[pr["v_idx"]]["func"].split("\n")
                lf = rows[pr["f_idx"]]["func"].split("\n")
                sm = difflib.SequenceMatcher(None, [x.strip() for x in lv], [x.strip() for x in lf], autojunk=False)
                reg = set()
                for tag, i1, i2, j1, j2 in sm.get_opcodes():
                    if tag != "equal":
                        reg.update(range(i1, i2) if i2 > i1 else [i1 - 1, i1])
                try:
                    ln = int(d["rec"].get("line", 0)) - 1
                except (TypeError, ValueError):
                    ln = -99
                c_tot += 1
                c_hit += any(abs(ln - x) <= 2 for x in reg)
            if c_tot:
                print(f"      trong {c_tot} cặp P-C: dòng nghi nhất trúng vùng bản vá ±2 ở {100.0 * c_hit / c_tot:.1f}% "
                      f"=> P-C 'đúng lý do' ≈ {100.0 * c_hit / len(ks):.1f}% số cặp")

    # ---- so với các nhánh đã lưu, trên cùng cặp ----
    print("\n################ Các nhánh đã lưu của dự án trên CÙNG các cặp")
    for n_arm, label in ((key["arms"]["code"]["n_pairs"], "mẫu code"), (key["arms"]["hint"]["n_pairs"], "mẫu hint/ctx")):
        sub = pairs[:n_arm]
        print(f"   --- {label}: {len(sub)} cặp ---")
        for name, rel in SAVED:
            p = paths.run_path(*rel.split("/"), "primevul_test_scores.jsonl")
            if not os.path.exists(p):
                continue
            s = {r["idx"]: float(r["logit"]) for r in load_jsonl(p)}
            med = statistics.median(s.values())
            ok = [pr for pr in sub if pr["v_idx"] in s and pr["f_idx"] in s]
            q0 = [quad(s[pr["v_idx"]] > 0, s[pr["f_idx"]] > 0) for pr in ok]
            qm = [quad(s[pr["v_idx"]] > med, s[pr["f_idx"]] > med) for pr in ok]
            rk = [1.0 if s[pr["v_idx"]] > s[pr["f_idx"]] else 0.5 if s[pr["v_idx"]] == s[pr["f_idx"]] else 0.0 for pr in ok]
            print(f"   {name:18s} t0 : " + fmt_quads(q0) + f" | rank {100.0 * statistics.mean(rk):.1f}")
            print(f"   {'':18s} med: " + fmt_quads(qm))

    # ---- so cặp giữa các lần chấm ----
    names = sorted(judged)
    if len(names) > 1:
        print("\n################ So giữa các lần chấm (trên cặp chung)")
        for i, x in enumerate(names):
            for y in names[i + 1:]:
                cm = [k for k in judged[x]["q0"] if k in judged[y]["q0"]]
                if not cm:
                    continue
                dn = [100.0 * (((judged[x]["q0"][k] == "C") - (judged[x]["q0"][k] == "R")) - ((judged[y]["q0"][k] == "C") - (judged[y]["q0"][k] == "R"))) for k in cm]
                lo, hi = boot(dn)
                same = 100.0 * sum(1 for k in cm if judged[x]["q0"][k] == judged[y]["q0"][k]) / len(cm)
                cc = sum(1 for k in cm if judged[x]["q0"][k] == "C" and judged[y]["q0"][k] == "C")
                print(f"   {x} vs {y}: n={len(cm)}; hiệu Net = {statistics.mean(dn):+.1f} [{lo:+.1f};{hi:+.1f}]; cùng kết cục {same:.1f}%; cùng P-C {cc}")


if __name__ == "__main__":
    main()
