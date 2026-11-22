"""E6 so với E5 trên CÙNG 45 cặp `post`: thêm ngữ cảnh cùng file có đổi phán quyết không.

Chạy từ exp5_line_labels:
    python thu_nghiem/5g_cham_mu_llm_manh/e6_compare.py --e5 thu_nghiem/5g_cham_mu_llm_manh/e5_out --e6 thu_nghiem/5g_cham_mu_llm_manh/e6_out
Chỉ dùng thư viện chuẩn.
"""
import argparse
import json
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))


def load(out_dir, prefix, items):
    res = {}
    for fn in sorted(os.listdir(out_dir)):
        if not re.match(r"^" + prefix + r"_[a-z0-9]+_B\d+\.jsonl$", fn):
            continue
        for l in open(os.path.join(out_dir, fn), encoding="utf-8"):
            l = l.strip()
            if l:
                try:
                    r = json.loads(l)
                except Exception:
                    continue
                if r.get("id") in items:
                    res[r["id"]] = r
    return res


def vul(r):
    return str(r.get("verdict", "")).upper().startswith("VULN")


def p(r):
    try:
        return float(r.get("p", 50))
    except Exception:
        return 50.0


def cat(v, f):
    return "PC" if vul(v) and not vul(f) else "PV" if vul(v) and vul(f) else "PB" if not vul(v) and not vul(f) else "PR"


def net(cs):
    return (sum(1 for c in cs if c == "PC") - sum(1 for c in cs if c == "PR")) / len(cs) * 100


def rank(prs):
    return sum(1.0 if a > b else (0.5 if a == b else 0.0) for a, b in prs) / len(prs) * 100


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--e5", required=True)
    ap.add_argument("--e6", required=True)
    a = ap.parse_args()
    k5 = json.load(open(os.path.join(HERE, "e5_key.json"), encoding="utf-8"))["items"]
    k6 = json.load(open(os.path.join(HERE, "e6_key.json"), encoding="utf-8"))["items"]
    r5, r6 = load(a.e5, "e5", k5), load(a.e6, "e6", k6)
    recs = {}
    for l in open(os.path.join(HERE, "e5_pairs.jsonl"), encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            recs[r["sha"]] = r

    def by_sha(key, res):
        d = {}
        for fid, it in key.items():
            if fid in res:
                d.setdefault(it["sha"], {})[it["target"]] = res[fid]
        return {s: (x[1], x[0]) for s, x in d.items() if 1 in x and 0 in x}
    b5, b6 = by_sha(k5, r5), by_sha(k6, r6)
    shas = sorted(s for s in b6 if s in b5)
    print(f"cặp có đủ cả E5 và E6: {len(shas)} (E6 đã về {len(r6)}/{len(k6)} hàm)")
    if not shas:
        return
    c5 = [cat(*b5[s]) for s in shas]
    c6 = [cat(*b6[s]) for s in shas]
    for nm, cs, b in (("E5 chỉ thân hàm", c5, b5), ("E6 + ngữ cảnh cùng file", c6, b6)):
        n = len(cs)
        fv = sum(1 for s in shas if vul(b[s][0])) / n * 100
        ff = sum(1 for s in shas if vul(b[s][1])) / n * 100
        rk = rank([(p(b[s][0]), p(b[s][1])) for s in shas])
        print(f"   {nm:<26} P-C {cs.count('PC') / n * 100:5.1f} | P-V {cs.count('PV') / n * 100:5.1f} | P-B {cs.count('PB') / n * 100:5.1f} | "
              f"P-R {cs.count('PR') / n * 100:5.1f} | Net {net(cs):+6.1f} | xếp hạng {rk:5.1f} | báo lỗi bản lỗi {fv:.1f}% / bản vá {ff:.1f}%")
    rng = random.Random(13)
    B = 4000
    dn, dr = [], []
    idx = list(range(len(shas)))
    for _ in range(B):
        ii = [idx[rng.randrange(len(idx))] for _ in idx]
        dn.append(net([c6[i] for i in ii]) - net([c5[i] for i in ii]))
        dr.append(rank([(p(b6[shas[i]][0]), p(b6[shas[i]][1])) for i in ii]) - rank([(p(b5[shas[i]][0]), p(b5[shas[i]][1])) for i in ii]))
    dn.sort()
    dr.sort()
    d = net(c6) - net(c5)
    print(f"\n== Net(E6) − Net(E5) = {d:+.1f} [{dn[int(.025 * B)]:+.1f}; {dn[int(.975 * B)]:+.1f}] (bootstrap theo cặp)")
    print(f"== Rank(E6) − Rank(E5) = {rank([(p(b6[s][0]), p(b6[s][1])) for s in shas]) - rank([(p(b5[s][0]), p(b5[s][1])) for s in shas]):+.1f} "
          f"[{dr[int(.025 * B)]:+.1f}; {dr[int(.975 * B)]:+.1f}]")
    verdict = ("ngữ cảnh cùng file GỠ được phần lớn (>= +20)" if d >= 20 else
               "ngữ cảnh cùng file KHÔNG gỡ được (<= +10)" if d <= 10 else "chưa phân định")
    print(f"== theo luật đã ghi trước: {verdict}")
    tr = {}
    for x, y in zip(c5, c6):
        tr[(x, y)] = tr.get((x, y), 0) + 1
    print("\nchuyển trạng thái E5 → E6:", ", ".join(f"{x}→{y}: {n}" for (x, y), n in sorted(tr.items())))
    print("\ncác bản lỗi bị báo ở E6 (đọc tay lý do so với tên bản vá):")
    for s in shas:
        v6, f6 = b6[s]
        if vul(v6) or vul(f6):
            print(f"  {recs[s]['cve']} {recs[s]['name']} | bản vá: {recs[s]['title'][:75]}")
            if vul(v6):
                print(f"      bản LỖI bị báo (p={v6.get('p')}): {str(v6.get('why'))[:150]}")
            if vul(f6):
                print(f"      bản VÁ bị báo (p={f6.get('p')}): {str(f6.get('why'))[:150]}")
    for lab, b in (("E5", b5), ("E6", b6)):
        both = [r for s in shas for r in b[s]]
        nn = sum(1 for r in both if str(r.get("needs", "")).strip().lower() in ("none", "")) / len(both) * 100
        mp1 = sum(p(b[s][0]) for s in shas) / len(shas)
        mp0 = sum(p(b[s][1]) for s in shas) / len(shas)
        print(f"   {lab}: needs=none {nn:.1f}% | p trung bình bản lỗi {mp1:.1f} / bản vá {mp0:.1f}")


if __name__ == "__main__":
    main()
