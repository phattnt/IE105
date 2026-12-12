"""Roadmap step E0 (thu_nghiem/5l_cong_cu_tinh_phu), part 2: run Cppcheck and Semgrep OSS on the E0 files (Colab CPU VM).

Configuration is fixed in 5l/README.md before any run; nothing here is tuned on the results.
  cppcheck --enable=warning,style,performance,portability --inconclusive --force --inline-suppr   (300 s per file)
  semgrep scan --config <semgrep-rules@8eb1ac1e>/c/lang --metrics=off                            (one scan per group dir)
Only findings whose line lies inside the target function are kept (manifest: func_start, func_lines).

Writes to --out:
  warnings.jsonl        {unit, group, tool, line (in file), func_line (0-based in the function), severity, rule}
  file_status.jsonl     per unit and tool: rc / timeout / seconds / analysis errors
  tool_meta.json        versions, command lines, rules commit, totals
  semgrep_<dir>.json    raw semgrep JSON per group dir

    python run_e0_tools.py --inputs /content/exp5/e0_inputs --rules /content/exp5/semgrep-rules/c/lang \
        --semgrep /content/sgvenv/bin/semgrep --out /content/exp5/e0_tools [--limit N]
"""
import argparse
import concurrent.futures as cf
import json
import os
import subprocess
import sys
import time
from pathlib import Path

CPPCHECK_FLAGS = ["--enable=warning,style,performance,portability", "--inconclusive", "--force", "--inline-suppr"]
CPPCHECK_TEMPLATE = "--template={line}|{severity}|{id}|{file}|{message}"
CPPCHECK_TIMEOUT = 300
CPPCHECK_ANALYSIS_ERRORS = {"syntaxError", "internalAstError", "unknownMacro", "internalError", "cppcheckError",
                            "preprocessorErrorDirective", "toomanyconfigs"}
RULES_COMMIT = "8eb1ac1eaf0926a8b0434a68552f74edcda40db4"


def load_manifest(d, limit=None):
    rows = [json.loads(l) for l in open(Path(d) / "manifest.jsonl", encoding="utf-8") if l.strip()]
    if limit:                                    # smoke: first `limit` pairs of each group, both versions
        keep, seen = [], {}
        for r in rows:
            g = seen.setdefault(r["group"], set())
            if r["pair_id"] in g or len(g) < limit:
                g.add(r["pair_id"])
                keep.append(r)
        rows = keep
    return rows


def version_of(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=120).stdout.strip()
    except Exception as e:                       # noqa: BLE001
        return f"unavailable: {e}"


def run_cppcheck(row, root):
    path = str(Path(root) / row["file"])
    t0 = time.time()
    try:
        p = subprocess.run(["cppcheck", *CPPCHECK_FLAGS, CPPCHECK_TEMPLATE, "--quiet", path],
                           capture_output=True, text=True, errors="replace", timeout=CPPCHECK_TIMEOUT)
        out, rc, timeout = p.stderr + "\n" + p.stdout, p.returncode, False
    except subprocess.TimeoutExpired as e:
        out = ((e.stderr or b"").decode("utf-8", "replace") if isinstance(e.stderr, bytes) else (e.stderr or ""))
        rc, timeout = None, True
    secs = round(time.time() - t0, 2)
    findings, errors = [], []
    for line in out.splitlines():
        parts = line.split("|", 4)
        if len(parts) < 5 or not parts[0].strip().isdigit():
            continue
        ln, sev, rid, f, msg = int(parts[0]), parts[1].strip(), parts[2].strip(), parts[3].strip(), parts[4].strip()
        if rid in CPPCHECK_ANALYSIS_ERRORS:
            errors.append(rid)
        if os.path.basename(f) != os.path.basename(path):
            continue
        findings.append({"line": ln, "severity": sev, "rule": rid})
    return row, findings, {"rc": rc, "timeout": timeout, "seconds": secs, "analysis_errors": sorted(set(errors))}


def run_semgrep(semgrep, rules, target, raw_out, jobs):
    cmd = [semgrep, "scan", "--config", rules, "--json", "--metrics=off", "--disable-version-check", "--no-git-ignore",
           "--timeout", "60", "--max-target-bytes", "0", "--jobs", str(jobs), "--quiet", target]
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    secs = round(time.time() - t0, 1)
    Path(raw_out).write_text(p.stdout, encoding="utf-8")
    try:
        js = json.loads(p.stdout)
    except json.JSONDecodeError:
        sys.exit(f"semgrep produced no JSON (rc {p.returncode}): {p.stderr[-2000:]}")
    return js, {"cmd": cmd, "rc": p.returncode, "seconds": secs, "stderr_tail": p.stderr[-1500:]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", required=True)
    ap.add_argument("--rules", required=True)
    ap.add_argument("--semgrep", default="semgrep")
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = load_manifest(a.inputs, a.limit)
    by_file = {r["file"]: r for r in rows}
    in_func = lambda r, ln: r["func_start"] <= ln < r["func_start"] + r["func_lines"]   # noqa: E731
    print(f"E0 tools: {len(rows)} units, jobs={a.jobs}", flush=True)

    meta = {"cppcheck_version": version_of(["cppcheck", "--version"]),
            "semgrep_version": version_of([a.semgrep, "--version"]),
            "rules_dir": a.rules, "rules_commit_expected": RULES_COMMIT,
            "cppcheck_cmd": ["cppcheck", *CPPCHECK_FLAGS, CPPCHECK_TEMPLATE, "--quiet", "<file>"],
            "cppcheck_timeout_s": CPPCHECK_TIMEOUT, "units": len(rows), "limit": a.limit}
    print(json.dumps({k: meta[k] for k in ("cppcheck_version", "semgrep_version")}), flush=True)

    warn_fh = open(out / "warnings.jsonl", "w", encoding="utf-8")
    stat_fh = open(out / "file_status.jsonl", "w", encoding="utf-8")
    t0 = time.time()
    n_done = 0
    with cf.ThreadPoolExecutor(max_workers=a.jobs) as ex:
        for row, finds, st in ex.map(lambda r: run_cppcheck(r, a.inputs), rows):
            n_done += 1
            kept = [f for f in finds if in_func(row, f["line"])]
            for f in kept:
                warn_fh.write(json.dumps({"unit": row["unit"], "group": row["group"], "tool": "cppcheck",
                                          "line": f["line"], "func_line": f["line"] - row["func_start"],
                                          "severity": f["severity"], "rule": f["rule"]}) + "\n")
            stat_fh.write(json.dumps({"unit": row["unit"], "group": row["group"], "tool": "cppcheck",
                                      "n_findings_file": len(finds), "n_findings_func": len(kept), **st}) + "\n")
            if n_done % 50 == 0 or n_done == len(rows):
                print(f"cppcheck {n_done}/{len(rows)}  {time.time() - t0:.0f}s", flush=True)
    meta["cppcheck_seconds"] = round(time.time() - t0, 1)

    sg_runs = {}
    for top in sorted({r["file"].split("/")[0] for r in rows}):
        target = str(Path(a.inputs) / top)
        if a.limit:                               # smoke: scan only the kept files, copied to a temp dir
            target = str(out / f"_smoke_{top}")
            for r in rows:
                if r["file"].startswith(top + "/"):
                    dst = Path(out) / f"_smoke_{top}" / Path(r["file"]).relative_to(top)
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes((Path(a.inputs) / r["file"]).read_bytes())
        print(f"semgrep on {top} ...", flush=True)
        js, st = run_semgrep(a.semgrep, a.rules, target, out / f"semgrep_{top}.json", a.jobs)
        sg_runs[top] = st
        per_unit_err = {}
        for e in js.get("errors", []):
            pth = e.get("path") or ""
            rel = top + "/" + os.path.relpath(pth, target).replace(os.sep, "/") if pth else ""
            if rel in by_file:                    # "PartialParsing" = scanned with parts skipped; "Syntax error" = not parsed
                t = e.get("type", "error")
                per_unit_err.setdefault(rel, []).append(t[0] if isinstance(t, list) and t else str(t))
        scanned = {top + "/" + os.path.relpath(p, target).replace(os.sep, "/")
                   for p in js.get("paths", {}).get("scanned", [])}
        n_res = {}
        for res in js.get("results", []):
            rel = top + "/" + os.path.relpath(res["path"], target).replace(os.sep, "/")
            r = by_file.get(rel)
            if r is None:
                continue
            ln = int(res["start"]["line"])
            n_res[rel] = n_res.get(rel, 0) + 1
            if in_func(r, ln):
                warn_fh.write(json.dumps({"unit": r["unit"], "group": r["group"], "tool": "semgrep", "line": ln,
                                          "func_line": ln - r["func_start"],
                                          "severity": res.get("extra", {}).get("severity", ""),
                                          "rule": res.get("check_id", "")}) + "\n")
        for r in rows:
            if r["file"].startswith(top + "/"):
                stat_fh.write(json.dumps({"unit": r["unit"], "group": r["group"], "tool": "semgrep",
                                          "scanned": r["file"] in scanned, "n_findings_file": n_res.get(r["file"], 0),
                                          "analysis_errors": per_unit_err.get(r["file"], [])}) + "\n")
        print(f"semgrep {top}: {len(js.get('results', []))} findings, {len(js.get('errors', []))} errors, "
              f"{len(scanned)} files scanned, {st['seconds']}s", flush=True)
    meta["semgrep_runs"] = sg_runs
    meta["total_seconds"] = round(time.time() - t0, 1)
    warn_fh.close()
    stat_fh.close()
    (out / "tool_meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
    print("E0_TOOLS_DONE", flush=True)


if __name__ == "__main__":
    main()
