"""E2, chấm TẠM khi chưa đủ lô: Net = (tỉ lệ báo lỗi ở bản lỗi) - (tỉ lệ báo lỗi ở bản vá).

Đẳng thức: Net = P-C - P-R = (P-C + P-V) - (P-V + P-R), nên không cần đủ hai bản của một cặp.
Hai bản của một cặp nằm ở hai lô khác nhau (giám khảo mù cặp), vì vậy khi mới có vài lô thì gần như
chưa có cặp nào đủ đôi; script này cho ước lượng sớm với khoảng tin cậy rộng.

Chạy từ exp5_line_labels:  python thu_nghiem/5g_cham_mu_llm_manh/e2_partial.py --out_dir thu_nghiem/5g_cham_mu_llm_manh/e2_out
"""
import argparse, json, os, random, re

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out_dir", required=True)
    a = ap.parse_args()
    key = json.load(open(os.path.join(HERE, "e2_key.json"), encoding="utf-8"))
    pairs = {p["rank"]: p for p in key["pairs"]}
    for arm in ("code", "hint", "ctx"):
        items = key["arms"][arm]["items"]
        res = {}
        for fn in sorted(os.listdir(a.out_dir)):
            m = re.match(rf"^{arm}_([a-z0-9]+)_B(\d+)\.jsonl$", fn)
            if not m:
                continue
            for l in open(os.path.join(a.out_dir, fn), encoding="utf-8"):
                l = l.strip()
                if not l:
                    continue
                try:
                    r = json.loads(l)
                except Exception:
                    print("  dòng hỏng trong", fn)
                    continue
                if r.get("id") in items:
                    res.setdefault(m.group(1), {})[r["id"]] = r
        for model, rr in res.items():
            print(f"\n#### arm={arm} model={model}: {len(rr)}/{len(items)} hàm")
            rows = [(items[f], r) for f, r in rr.items()]

            def flag(r):
                return str(r.get("verdict", "")).upper().startswith("VULN")

            def show(label, sel):
                V = [r for it, r in rows if it["target"] == 1 and sel(it, r)]
                F = [r for it, r in rows if it["target"] == 0 and sel(it, r)]
                if len(V) < 3 or len(F) < 3:
                    print(f"  {label}: quá ít (n={len(V)}+{len(F)})")
                    return
                fv, ff = [flag(r) for r in V], [flag(r) for r in F]
                net = sum(fv) / len(fv) - sum(ff) / len(ff)
                rng = random.Random(1)
                bs = []
                for _ in range(4000):
                    x = [fv[rng.randrange(len(fv))] for _ in fv]
                    y = [ff[rng.randrange(len(ff))] for _ in ff]
                    bs.append(sum(x) / len(x) - sum(y) / len(y))
                bs.sort()
                pv = [float(r.get("p", 50)) for r in V]
                pf = [float(r.get("p", 50)) for r in F]
                auc = sum((x > y) + 0.5 * (x == y) for x in pv for y in pf) / (len(pv) * len(pf))
                print(f"  {label}: bản lỗi báo {sum(fv)}/{len(fv)} = {sum(fv) / len(fv) * 100:.1f}% | bản vá báo {sum(ff)}/{len(ff)} = "
                      f"{sum(ff) / len(ff) * 100:.1f}% | Net ~ {net * 100:+.1f} [{bs[100] * 100:+.1f}; {bs[3900] * 100:+.1f}] | "
                      f"ROC p lỗi-vs-vá (không ghép) {auc:.3f} | p tb {sum(pv) / len(pv):.0f} vs {sum(pf) / len(pf):.0f}")

            show("tất cả", lambda it, r: True)
            show("tự khai nhớ CVE", lambda it, r: str(r.get("recognized", "no")).lower() == "cve")
            show("không nhớ CVE", lambda it, r: str(r.get("recognized", "no")).lower() != "cve")
            show("manual=local", lambda it, r: pairs[it["pair_rank"]].get("manual") == "local")
            show("tax=local*", lambda it, r: str(pairs[it["pair_rank"]].get("tax", "")).startswith("local"))
            rec = {}
            nn = 0
            for it, r in rows:
                rec[str(r.get("recognized", "no")).lower()] = rec.get(str(r.get("recognized", "no")).lower(), 0) + 1
                nn += str(r.get("needs", "")).strip().lower() in ("none", "")
            print(f"  tự khai recognized: {rec}; needs=none: {nn}/{len(rows)} = {nn / len(rows) * 100:.1f}%")
            # đủ đôi
            byp = {}
            for it, r in rows:
                byp.setdefault(it["pair_rank"], {})[it["target"]] = r
            full = [(d[1], d[0]) for d in byp.values() if 0 in d and 1 in d]
            if full:
                c = sum(flag(v) and not flag(f) for v, f in full)
                vv = sum(flag(v) and flag(f) for v, f in full)
                b = sum((not flag(v)) and (not flag(f)) for v, f in full)
                rr_ = sum((not flag(v)) and flag(f) for v, f in full)
                print(f"  cặp đủ đôi: {len(full)} | P-C {c} P-V {vv} P-B {b} P-R {rr_}")


if __name__ == "__main__":
    main()
