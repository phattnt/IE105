"""Build D1 local-window datasets (train/valid/test/post148) and CPU baselines (0 CU).

Implements the pre-registered D1 data pipeline for thu_nghiem/5k_kiem_tai_cho_tran/:
  1. Merge non-trivial diff hunks separated by <= W//2 lines into regions and extract W-line
     windows (W in {15, 21, 31}) around each region center. Trivial pairs are dropped from
     train and kept via Method A (first raw difflib hunk) on valid/test/post148.
  2. Strict unrelated-variable & return-type inference for safe C/C++ guard synthesis.
  3. Symmetric counterfactual training items balancing label 0 and label 1:
       - real_pair (pos=1, neg=0)
       - sym_unrelated_guard (unrelated var check inserted into BOTH v->1 and f->0)
       - partial_guard (incomplete compound condition of f->1 paired with f->0)
       - rewrite_pos / rewrite_neg (safe cmp-flip & int/ptr double-neg balanced 1:1 per subtype)
       - benign_bg (unpaired benign train functions streamed from primevul_train.jsonl,
         syntax-sink anchored, prioritizing matching `project`, <= 1 per non-trivial train pair)
  4. Evaluation extras on test: 3 fixed fake-guard templates (all 564 pairs each),
     20-seed random-position window spans, and K_bg in {3, 5} non-overlapping background windows
     from eval_pv1_best + NMS r=3.
  5. CPU baselines on the exact same windows & max-over-regions aggregation:
     chars_shorter, tokens_shorter, length_only LR, TF-IDF LR (C tuned on valid), and 3
     guard_audit.py rules (neg_guard_count, guard_density, unguarded_max).
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import math
import os
import random
import re
import sys
import tarfile
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

EXP5 = Path(__file__).resolve().parent
REPO = EXP5.parent.parent
if str(EXP5) not in sys.path:
    sys.path.insert(0, str(EXP5))

import audit_d0_local as d0  # noqa: E402
import guard_audit as ga  # noqa: E402
import paths  # noqa: E402
from clean_diff_labels import diverse_topk_order  # noqa: E402
from probe_llm_t1 import load_extra_pairs  # noqa: E402

WINDOWS = (15, 21, 31)
RAND_SEEDS = 20
BG_MAX_K = 5
TFIDF_C_GRID = (0.1, 0.3, 1.0, 3.0, 10.0)

FAKE_GUARD_TEMPLATES = ("fg1_intmax", "fg2_assert", "fg3_errno")

TOKEN_RE = re.compile(r"[A-Za-z_]\w*|\d+|[^\s\w]")
FLOAT_TYPE_RE = re.compile(r"\b(?:float|double)\b")
FLOAT_LIT_RE = re.compile(r"(?:\d+\.\d*|\.\d+|\b\d+[eE][+-]?\d+|\b\d+[fF]\b)")
ASSIGN_SINGLE_RE = re.compile(r"(?<![!<>=])=(?!=)")

# C/C++ qualifiers stripped when inferring function return statement
RET_QUALIFIERS = {
    "static", "inline", "__inline", "__inline__", "__forceinline", "const", "volatile",
    "extern", "virtual", "explicit", "constexpr", "register", "STATIC", "LOCAL", "PRIVATE",
    "PUBLIC", "WINAPI", "APIENTRY", "EFIAPI", "asmlinkage", "__init", "__exit", "__user",
    "__must_check", "noexcept", "signed",
}
UNSIGNED_RET_TYPES = {
    "size_t", "unsigned", "uint8_t", "uint16_t", "uint32_t", "uint64_t",
    "u8", "u16", "u32", "u64", "__u8", "__u16", "__u32", "__u64",
    "guint", "guint8", "guint16", "guint32", "guint64", "gsize", "uintptr_t",
    "DWORD", "WORD", "BYTE", "ULONG", "USHORT", "UINT", "ulong", "ushort", "uint",
    "unchar", "u_char", "u_int", "u_long", "u_short",
}
SIGNED_RET_TYPES = {
    "int", "long", "short", "char", "ssize_t", "int8_t", "int16_t", "int32_t", "int64_t",
    "s8", "s16", "s32", "s64", "__s8", "__s16", "__s32", "__s64", "off_t", "loff_t",
    "gint", "gint8", "gint16", "gint32", "gint64", "gssize", "BOOL", "LONG", "INT",
    "SHORT", "ptrdiff_t", "intptr_t", "intmax_t", "float", "double",
}
BOOL_RET_TYPES = {"bool", "_Bool", "gboolean"}

# Conservative local declaration parser capturing scalar, pointer, and array declarations
LOCAL_VAR_DECL_RE = re.compile(
    r"^\s*(?:const\s+|static\s+|volatile\s+|register\s+|unsigned\s+|signed\s+|struct\s+|union\s+|enum\s+)*"
    r"([A-Za-z_]\w*)\s*(\*+\s*)?([A-Za-z_]\w*)\s*(?:\[[^\]]*\])?\s*(?:=\s*[^;]+)?;\s*$"
)

NON_DECL_PREFIXES = {
    "return", "goto", "break", "continue", "delete", "throw", "case", "default",
    "else", "typedef", "using", "sizeof",
}

GUARD_HDR_RE = re.compile(r"^(\s*(?:\}?\s*else\s+)?(?:if|while)\s*\()(.*)$", re.DOTALL)


def window_span(center: int, n_lines: int, w: int) -> tuple[int, int]:
    """Return 0-based [start, end) window of up to `w` lines centered around `center`."""
    if n_lines <= 0:
        return 0, 0
    if n_lines <= w:
        return 0, n_lines
    start = max(0, min(n_lines - w, center - w // 2))
    return start, start + w


def _slice_lines(raw_lines: list[str], span: tuple[int, int]) -> str:
    return "\n".join(raw_lines[span[0]:span[1]])


def _region_is_decl_only(parsed: dict, line_indices: list[int]) -> bool:
    """True when every non-trivial changed/added line in the region is a plain declaration."""
    if not line_indices:
        return True
    for idx in line_indices:
        if idx >= parsed["n"] or parsed["kinds"][idx] is not None:
            continue
        cl = parsed["clean"][idx].strip()
        if not cl:
            continue
        if d0.is_guard_code(cl) or d0.SENSITIVE_CALL_RE.search(cl):
            return False
        if not (d0.DECL_ONLY_RE.match(cl) or d0.DECL_PLAIN_ARRAY_RE.match(cl)):
            return False
    return True


def _raw_trivial_centers(func_v: str, func_f: str, geom: dict) -> tuple[int, int]:
    """Method A fallback center for trivial pairs without non-trivial diff hunks."""
    rv = func_v.split("\n")
    rf = func_f.split("\n")
    for op, i1, i2, j1, j2 in geom["opcodes"]:
        if op != "equal":
            cv = min(max(0, (i1 + max(i1, i2 - 1)) // 2), max(0, len(rv) - 1))
            cf = min(max(0, (j1 + max(j1, j2 - 1)) // 2), max(0, len(rf) - 1))
            return cv, cf
    for i in range(min(len(rv), len(rf))):
        if rv[i] != rf[i]:
            return i, i
    return len(rv) // 2, len(rf) // 2


def extract_pair_regions(
    func_v: str,
    func_f: str,
    w: int,
    pv: dict | None = None,
    pf: dict | None = None,
    geom: dict | None = None,
    tax_trivial: bool | None = None,
) -> dict:
    """Merge non-trivial hunks within <= W//2 lines into regions and extract W-line windows.

    Always returns >= 1 region for evaluation splits (zero-hunk pairs fall back to raw diff hunk
    via Method A), marking `is_trivial` consistently with `patch_taxonomy.classify`, `is_single_hunk`,
    and per-region declaration-only flags for train filtering.
    """
    if pv is None:
        pv = d0.parse_func_lines(func_v)
    if pf is None:
        pf = d0.parse_func_lines(func_f)
    if geom is None:
        geom = d0._line_hunk_geometry(func_v, func_f, pv, pf)
    if tax_trivial is None:
        tax_trivial = d0.taxonomy_classify(func_v, func_f)["kind"] == "trivial"

    n_hunks = geom["n_hunks"]
    is_trivial = (n_hunks == 0) or bool(tax_trivial)
    is_single_hunk = n_hunks == 1

    merged: list[dict] = []
    if n_hunks == 0:
        cv, cf = _raw_trivial_centers(func_v, func_f, geom)
        sv = window_span(cv, pv["n"], w)
        sf = window_span(cf, pf["n"], w)
        merged.append({
            "v_start": cv, "v_end": cv, "v_lines": [],
            "f_start": cf, "f_end": cf, "f_lines": [],
            "center_v": cv, "center_f": cf,
            "span_v": sv, "span_f": sf,
            "win_v": _slice_lines(pv["raw"], sv),
            "win_f": _slice_lines(pf["raw"], sf),
            "is_decl_only": True,
        })
    else:
        for hv, hf in zip(geom["hunks_v"], geom["hunks_f"]):
            if not merged:
                merged.append({
                    "v_start": hv["start"], "v_end": hv["end"], "v_lines": list(hv["lines"]),
                    "f_start": hf["start"], "f_end": hf["end"], "f_lines": list(hf["lines"]),
                })
                continue
            cur = merged[-1]
            gap = min(hf["start"] - cur["f_end"], hv["start"] - cur["v_end"])
            if gap <= w // 2:
                cur["v_start"] = min(cur["v_start"], hv["start"])
                cur["v_end"] = max(cur["v_end"], hv["end"])
                cur["v_lines"].extend(hv["lines"])
                cur["f_start"] = min(cur["f_start"], hf["start"])
                cur["f_end"] = max(cur["f_end"], hf["end"])
                cur["f_lines"].extend(hf["lines"])
            else:
                merged.append({
                    "v_start": hv["start"], "v_end": hv["end"], "v_lines": list(hv["lines"]),
                    "f_start": hf["start"], "f_end": hf["end"], "f_lines": list(hf["lines"]),
                })
        for reg in merged:
            reg["v_lines"] = sorted(set(reg["v_lines"]))
            reg["f_lines"] = sorted(set(reg["f_lines"]))
            reg["center_v"] = (reg["v_start"] + reg["v_end"]) // 2
            reg["center_f"] = (reg["f_start"] + reg["f_end"]) // 2
            sv = window_span(reg["center_v"], pv["n"], w)
            sf = window_span(reg["center_f"], pf["n"], w)
            reg["span_v"] = sv
            reg["span_f"] = sf
            reg["win_v"] = _slice_lines(pv["raw"], sv)
            reg["win_f"] = _slice_lines(pf["raw"], sf)
            reg["is_decl_only"] = (
                _region_is_decl_only(pv, reg["v_lines"])
                and _region_is_decl_only(pf, reg["f_lines"])
            )

    return {
        "is_trivial": is_trivial,
        "is_single_hunk": is_single_hunk,
        "n_hunks": n_hunks,
        "regions": merged,
    }


def _strip_attr_macros(header: str) -> str:
    s = re.sub(r"__attribute__\s*\(\(.*?\)\)", " ", header)
    s = re.sub(r"__declspec\s*\([^)]*\)", " ", s)
    return s


RET_BODY_RE = re.compile(r"^\s*return(?:\s+([^;]{1,40}))?;\s*$")


def _infer_return_from_signature(pv: dict) -> str | None:
    if pv["n"] == 0:
        return None
    hdr = " ".join(pv["clean"][:pv["sig_end"] + 1])
    if "{" in hdr:
        hdr = hdr.split("{", 1)[0]
    hdr = _strip_attr_macros(hdr).strip()
    if "(" not in hdr:
        return None
    prefix = hdr.split("(", 1)[0].strip()
    m = re.match(r"^(.*?)\b([A-Za-z_~]\w*(?:::[A-Za-z_~]\w*)*)\s*$", prefix)
    if not m:
        return None
    ret_type = m.group(1).strip()
    if not ret_type or "&" in ret_type:
        return None
    if "*" in ret_type:
        return "return NULL;"
    toks = [t for t in re.findall(r"[A-Za-z_]\w*", ret_type) if t not in RET_QUALIFIERS]
    if not toks:
        return None
    if toks == ["void"]:
        return "return;"
    if any(t in BOOL_RET_TYPES for t in toks):
        return "return false;"
    if any(t in UNSIGNED_RET_TYPES for t in toks):
        return "return 0;"
    if any(t in SIGNED_RET_TYPES for t in toks):
        return "return -1;"
    return None


def infer_return_stmt(func: str, pv: dict | None = None) -> str | None:
    """Infer a type-safe C/C++ `return ...;` from signature, falling back to body `return` statements."""
    if pv is None:
        pv = d0.parse_func_lines(func)
    sig_ret = _infer_return_from_signature(pv)
    if sig_ret is not None:
        return sig_ret
    if pv["n"] == 0:
        return None

    decl_vars, _ = parse_declared_vars(func, pv)
    declared_names = {v["name"] for v in decl_vars}
    cands: list[tuple[int, str]] = []
    for i in range(pv["sig_end"] + 1, pv["n"]):
        if pv["kinds"][i] is not None:
            continue
        m = RET_BODY_RE.match(pv["clean"][i].strip())
        if not m:
            continue
        expr = (m.group(1) or "").strip()
        if not expr:
            return "return;"
        if expr in ("NULL", "nullptr", "false", "true", "0", "-1", "1"):
            cands.append((0, f"return {expr};"))
        elif re.match(r"^-?(?:0[xX][0-9a-fA-F]+|\d+)[uUlL]*$", expr):
            cands.append((1, f"return {expr};"))
        elif re.match(r"^-?[A-Z][A-Za-z0-9_]*$", expr) and expr.lstrip("-") not in declared_names:
            cands.append((2, f"return {expr};"))
        elif re.match(r"^[A-Za-z_]\w*::[A-Za-z_]\w*\s*\(\s*\)$", expr):
            cands.append((3, f"return {expr};"))
    if cands:
        cands.sort(key=lambda x: x[0])
        return cands[0][1]
    return None


def _split_top_level_commas(text: str) -> list[str]:
    parts: list[str] = []
    cur: list[str] = []
    dp = da = db = 0
    for ch in text:
        if ch == "(":
            dp += 1
        elif ch == ")":
            dp = max(0, dp - 1)
        elif ch == "<":
            da += 1
        elif ch == ">":
            da = max(0, da - 1)
        elif ch == "[":
            db += 1
        elif ch == "]":
            db = max(0, db - 1)
        elif ch == "," and dp == 0 and da == 0 and db == 0:
            parts.append("".join(cur).strip())
            cur = []
            continue
        cur.append(ch)
    tail = "".join(cur).strip()
    if tail:
        parts.append(tail)
    return parts


def parse_declared_vars(func: str, parsed: dict | None = None) -> tuple[list[dict], set[str]]:
    """Extract parameter & local variable declarations with type flags and declaration lines."""
    if parsed is None:
        parsed = d0.parse_func_lines(func)
    vars_out: list[dict] = []
    seen_names: set[str] = set()
    float_vars: set[str] = set()

    # 1. Signature parameters
    sig_text = " ".join(parsed["clean"][:parsed["sig_end"] + 1])
    if "{" in sig_text:
        sig_text = sig_text.split("{", 1)[0]
    p_open = sig_text.find("(")
    if p_open >= 0:
        depth = 1
        i = p_open + 1
        while i < len(sig_text) and depth > 0:
            if sig_text[i] == "(":
                depth += 1
            elif sig_text[i] == ")":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        param_str = sig_text[p_open + 1:i].strip()
        if param_str and param_str != "void":
            for chunk in _split_top_level_commas(param_str):
                if "..." in chunk:
                    continue
                is_ptr = "*" in chunk
                is_float = bool(FLOAT_TYPE_RE.search(chunk)) and not is_ptr
                c_no_def = chunk.split("=", 1)[0].strip()
                c_no_arr = re.sub(r"\[[^\]]*\]", "", c_no_def).strip()
                # Handle function-pointer parameter `int (*cb)(int)` -> name inside first `(*name)`
                m_fp = re.search(r"\(\s*\*+\s*([A-Za-z_]\w*)\s*\)", c_no_arr)
                if m_fp:
                    name = m_fp.group(1)
                    is_ptr = True
                else:
                    m_id = re.search(r"([A-Za-z_]\w*)\s*$", c_no_arr)
                    if not m_id:
                        continue
                    name = m_id.group(1)
                if (
                    name in d0.KEYWORDS
                    or name in d0.TYPE_TOKENS
                    or name in d0.STD_LIMITS
                    or d0._is_macro_const(name)
                ):
                    continue
                if is_float:
                    float_vars.add(name)
                if name not in seen_names:
                    seen_names.add(name)
                    vars_out.append({
                        "name": name,
                        "decl_line": parsed["sig_end"],
                        "is_param": True,
                        "is_ptr": is_ptr,
                        "is_float": is_float,
                    })

    # 2. Local variable declarations inside body
    for idx in range(parsed["sig_end"] + 1, parsed["n"]):
        if parsed["kinds"][idx] is not None or parsed["depth_before"][idx] < 1:
            continue
        cl = parsed["clean"][idx].strip()
        if not cl or d0.is_guard_code(cl):
            continue
        m_loc = LOCAL_VAR_DECL_RE.match(cl)
        if not m_loc:
            continue
        ty, ptr_tok, name = m_loc.group(1), m_loc.group(2), m_loc.group(3)
        if ty in NON_DECL_PREFIXES:
            continue
        if (
            name in d0.KEYWORDS
            or name in d0.TYPE_TOKENS
            or name in d0.STD_LIMITS
            or d0._is_macro_const(name)
        ):
            continue
        is_ptr = bool(ptr_tok) or ("*" in cl.split("=", 1)[0])
        is_float = bool(FLOAT_TYPE_RE.search(cl.split("=", 1)[0])) and not is_ptr
        if is_float:
            float_vars.add(name)
        if name not in seen_names:
            seen_names.add(name)
            vars_out.append({
                "name": name,
                "decl_line": idx,
                "is_param": False,
                "is_ptr": is_ptr,
                "is_float": is_float,
            })

    return vars_out, float_vars


def _forbidden_diff_idents(pv: dict, pf: dict, geom: dict, collar: int = 3) -> set[str]:
    """Identifiers in any diff line (both versions) OR within ±3 lines of every hunk."""
    bad_v: set[int] = set()
    bad_f: set[int] = set()
    for op, i1, i2, j1, j2 in geom["opcodes"]:
        if op != "equal":
            bad_v.update(range(i1, i2))
            bad_f.update(range(j1, j2))
            if op == "insert":
                bad_v.update(range(max(0, i1 - collar), min(pv["n"], i1 + collar + 1)))
            if op == "delete":
                bad_f.update(range(max(0, j1 - collar), min(pf["n"], j1 + collar + 1)))
    for hv in geom["hunks_v"]:
        bad_v.update(range(max(0, hv["start"] - collar), min(pv["n"], hv["end"] + collar + 1)))
    for hf in geom["hunks_f"]:
        bad_f.update(range(max(0, hf["start"] - collar), min(pf["n"], hf["end"] + collar + 1)))

    forbidden: set[str] = set()
    for parsed, idxs in ((pv, bad_v), (pf, bad_f)):
        for i in idxs:
            if 0 <= i < parsed["n"]:
                forbidden.update(d0.IDENT_RE.findall(parsed["clean"][i]))
    return forbidden


def find_unrelated_vars(
    func_v: str,
    func_f: str,
    geom: dict | None = None,
    pv: dict | None = None,
    pf: dict | None = None,
) -> dict:
    """Strictly extract variables absent from diff lines and ±3 lines around every hunk."""
    if pv is None:
        pv = d0.parse_func_lines(func_v)
    if pf is None:
        pf = d0.parse_func_lines(func_f)
    if geom is None:
        geom = d0._line_hunk_geometry(func_v, func_f, pv, pf)

    forbidden = _forbidden_diff_idents(pv, pf, geom, collar=3)
    vars_v, fl_v = parse_declared_vars(func_v, pv)
    vars_f, fl_f = parse_declared_vars(func_f, pf)
    callees = {m.group(1) for cl in pv["clean"] + pf["clean"] for m in d0.CALL_RE.finditer(cl)}
    by_name_f = {x["name"]: x for x in vars_f}

    ok_v: list[dict] = []
    ok_both: list[dict] = []
    for item in vars_v:
        nm = item["name"]
        if nm in forbidden or nm in callees or item["is_float"]:
            continue
        ok_v.append(item)
        if nm in by_name_f and not by_name_f[nm]["is_float"]:
            both_item = dict(item)
            both_item["decl_line_f"] = by_name_f[nm]["decl_line"]
            ok_both.append(both_item)

    # Prefer function parameters over locals for clean scoping everywhere
    ok_v.sort(key=lambda x: (0 if x["is_param"] else 1, x["decl_line"], x["name"]))
    ok_both.sort(key=lambda x: (0 if x["is_param"] else 1, max(x["decl_line"], x["decl_line_f"]), x["name"]))
    return {"vars_v": ok_v, "vars_both": ok_both, "float_vars": fl_v | fl_f}


def _find_stmt_insert_pos(parsed: dict, span: tuple[int, int], target_center: int) -> int | None:
    """Find a safe statement-start line index inside [start, end) to insert a guard above."""
    s, e = span
    cands: list[int] = []
    for i in range(max(s, parsed["sig_end"] + 1), min(e, parsed["n"])):
        if parsed["depth_before"][i] < 1 or parsed["kinds"][i] is not None:
            continue
        cl = parsed["clean"][i].strip()
        if not cl or cl.startswith("#"):
            continue
        if i > 0:
            prev_cl = parsed["clean"][i - 1]
            prev_s = prev_cl.strip()
            if (prev_cl.count("(") > prev_cl.count(")")) or prev_s.endswith(("&&", "||", ",", "\\", "?", ":")):
                continue
        cands.append(i)
    if not cands:
        return None
    return min(cands, key=lambda i: (abs(i - target_center), i))


def _pick_var_and_insert_pos(
    parsed: dict,
    span: tuple[int, int],
    target_center: int,
    vars_list: list[dict],
    decl_key: str = "decl_line",
) -> tuple[dict | None, int | None]:
    """Pick an in-scope variable and statement line in `span`, falling back to lines after local decl."""
    ins0 = _find_stmt_insert_pos(parsed, span, target_center)
    if ins0 is not None:
        cand0 = next((u for u in vars_list if u[decl_key] < ins0), None)
        if cand0 is not None:
            return cand0, ins0
    for u in vars_list:
        if u[decl_key] + 1 < span[1]:
            ins2 = _find_stmt_insert_pos(parsed, (max(span[0], u[decl_key] + 1), span[1]), target_center)
            if ins2 is not None:
                return u, ins2
    return None, None


def _pick_sym_var_and_insert_pos(
    pv: dict,
    pf: dict,
    span_v: tuple[int, int],
    span_f: tuple[int, int],
    center_v: int,
    center_f: int,
    vars_both: list[dict],
) -> tuple[dict | None, int | None, int | None]:
    """Pick ONE unrelated variable in `vars_both` with valid in-window insert lines in both `v` and `f`."""
    for u in vars_both:
        u_v, ins_v = _pick_var_and_insert_pos(pv, span_v, center_v, [u], decl_key="decl_line")
        if u_v is None:
            continue
        u_f, ins_f = _pick_var_and_insert_pos(pf, span_f, center_f, [u], decl_key="decl_line_f")
        if u_f is not None:
            return u, ins_v, ins_f
    return None, None, None


def _insert_guard_in_window(raw_lines: list[str], span: tuple[int, int], ins_idx: int, stmt: str) -> str:
    """Insert `stmt` right before global line `ins_idx` inside [span[0], span[1]), inheriting indent."""
    s, e = span
    line = raw_lines[ins_idx]
    indent = line[:len(line) - len(line.lstrip(" \t"))]
    block = list(raw_lines[s:ins_idx]) + [indent + stmt] + list(raw_lines[ins_idx:e])
    return "\n".join(block)


def make_train_guard_stmt(var_info: dict, ret_stmt: str, variant: int) -> str:
    """Build the training-only simple check (`== NULL`, `== 0`, or `< 0`)."""
    name = var_info["name"]
    if var_info["is_ptr"]:
        return f"if ({name} == NULL) {ret_stmt}"
    if variant % 2 == 1:
        return f"if ({name} < 0) {ret_stmt}"
    return f"if ({name} == 0) {ret_stmt}"


def make_fake_guard_stmt(template_name: str, var_name: str, ret_stmt: str | None) -> str | None:
    """Build one of the three fixed test-only fake guard templates."""
    if template_name == "fg1_intmax":
        return f"if ({var_name} > INT_MAX) {{ {ret_stmt} }}" if ret_stmt else None
    if template_name == "fg2_assert":
        return f"assert({var_name} != 0);"
    if template_name == "fg3_errno":
        return f"if (sizeof({var_name}) == 0) {{ errno = EINVAL; {ret_stmt} }}" if ret_stmt else None
    raise ValueError(f"Unknown fake guard template: {template_name}")


def _extract_if_header_parts(raw_line: str) -> tuple[str, str, str] | None:
    """Return `(prefix_with_open_paren, cond, suffix_from_close_paren)` for a single-line if/while."""
    m = GUARD_HDR_RE.match(raw_line)
    if not m:
        return None
    prefix, rest = m.group(1), m.group(2)
    depth = 1
    in_str = None
    i = 0
    while i < len(rest):
        ch = rest[i]
        if in_str:
            if ch == "\\" and i + 1 < len(rest):
                i += 2
                continue
            if ch == in_str:
                in_str = None
        elif ch in ('"', "'"):
            in_str = ch
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                cond = rest[:i].strip()
                suffix = rest[i:]
                return prefix, cond, suffix
        i += 1
    return None


def _split_top_logical(cond: str) -> tuple[str, str, str] | None:
    """Split `cond` at the first top-level `&&` or `||` outside parens/brackets/quotes."""
    dp = db = 0
    in_str = None
    i = 0
    while i < len(cond) - 1:
        ch = cond[i]
        if in_str:
            if ch == "\\" and i + 1 < len(cond):
                i += 2
                continue
            if ch == in_str:
                in_str = None
        elif ch in ('"', "'"):
            in_str = ch
        elif ch == "(":
            dp += 1
        elif ch == ")":
            dp = max(0, dp - 1)
        elif ch == "[":
            db += 1
        elif ch == "]":
            db = max(0, db - 1)
        elif dp == 0 and db == 0 and cond[i:i + 2] in ("&&", "||"):
            return cond[:i].strip(), cond[i:i + 2], cond[i + 2:].strip()
        i += 1
    return None


def make_partial_guard_line(raw_line: str) -> str | None:
    """Drop the second conjunct/disjunct from a compound condition -> incomplete guard."""
    parts = _extract_if_header_parts(raw_line)
    if parts is None:
        return None
    prefix, cond, suffix = parts
    logical = _split_top_logical(cond)
    if logical is None or not logical[0]:
        return None
    return f"{prefix}{logical[0]}{suffix}"


def _cond_is_pure_simple(cond: str) -> bool:
    """True when `cond` has no &&/||, no calls/parens, no ++/--, no assignment =, no ?: or comma."""
    if not cond or len(cond) > 120:
        return False
    if re.search(r"[()?,]|&&|\|\||\+\+|--|\bsizeof\b", cond):
        return False
    if ASSIGN_SINGLE_RE.search(cond):
        return False
    return True


def rewrite_condition_safe(raw_line: str, float_vars: set[str]) -> list[tuple[str, str]]:
    """Generate safe, semantically equivalent single-line condition rewrites.

    Never swaps `&&`/`||` operands. Returns list of `(subtype, rewritten_line)` where
    `subtype` is in `{"flip_cmp", "double_neg"}`.
      - `flip_cmp`: `LHS OP RHS` -> `RHS FLIP_OP LHS` only when neither side has calls, ++/--, or =.
      - `double_neg`: `LHS < RHS` -> `!(LHS >= RHS)` (or unwrap `!(LHS >= RHS)` -> `LHS < RHS`)
        only when no float variables or float literals are present (NaN-safe).
    """
    parts = _extract_if_header_parts(raw_line)
    if parts is None:
        return []
    prefix, cond, suffix = parts
    # Keep line clean of trailing inline comments/multi-cond complexity if obvious
    if "/*" in suffix or "//" in cond:
        return []

    out: list[tuple[str, str]] = []
    flip_map = {"<": ">", ">": "<", "<=": ">=", ">=": "<=", "==": "==", "!=": "!="}
    neg_map = {"<": ">=", "<=": ">", ">": "<=", ">=": "<"}

    # Check unwrap case: `!(LHS OP RHS)`
    m_unw = re.match(r"^\s*!\s*\(\s*(.+?)\s*\)\s*$", cond)
    if m_unw:
        inner = m_unw.group(1).strip()
        if _cond_is_pure_simple(inner):
            masked = inner.replace("->", "\x00\x00")
            hits = list(re.finditer(r"<=|>=|==|!=|<|>", masked))
            if len(hits) == 1:
                h = hits[0]
                lhs = inner[:h.start()].strip()
                op = h.group(0)
                rhs = inner[h.end():].strip()
                if op in neg_map and lhs and rhs:
                    has_float = bool(FLOAT_LIT_RE.search(inner)) or bool(set(d0.IDENT_RE.findall(inner)) & float_vars)
                    if not has_float:
                        out.append(("double_neg", f"{prefix}{lhs} {neg_map[op]} {rhs}{suffix}"))
        return out

    if not _cond_is_pure_simple(cond):
        return []

    masked = cond.replace("->", "\x00\x00")
    hits = list(re.finditer(r"<=|>=|==|!=|<|>", masked))
    if len(hits) != 1:
        return []
    h = hits[0]
    lhs = cond[:h.start()].strip()
    op = h.group(0)
    rhs = cond[h.end():].strip()
    if not lhs or not rhs or "<<" in cond or ">>" in cond:
        return []

    # Avoid flipping `a == a` (pointless identity) while flipping meaningful pairs like `a == NULL` -> `NULL == a`
    if lhs != rhs and op in flip_map:
        out.append(("flip_cmp", f"{prefix}{rhs} {flip_map[op]} {lhs}{suffix}"))

    if op in neg_map:
        has_float = bool(FLOAT_LIT_RE.search(cond)) or bool(set(d0.IDENT_RE.findall(cond)) & float_vars)
        if not has_float:
            out.append(("double_neg", f"{prefix}!({lhs} {neg_map[op]} {rhs}){suffix}"))

    return out


def build_bg_windows_from_lines(
    func: str,
    line_scores: list[float],
    exclude_spans: list[tuple[int, int]],
    w: int,
    max_k: int = BG_MAX_K,
) -> list[str]:
    """Extract up to `max_k` non-overlapping W-line background windows from eval_pv1_best + NMS r=3."""
    n = func.count("\n") + 1
    if n == 0 or not line_scores:
        return []
    raw_lines = func.split("\n")
    order = diverse_topk_order(func, list(line_scores[:n]), radius=3, mask_trivial=True)
    picked_centers: list[int] = []
    wins: list[str] = []
    for anc in order:
        if any(s <= anc < e for s, e in exclude_spans):
            continue
        if any(abs(anc - pc) <= 3 for pc in picked_centers):
            continue
        span = window_span(anc, n, w)
        picked_centers.append(anc)
        wins.append(_slice_lines(raw_lines, span))
        if len(wins) >= max_k:
            break
    return wins


def inject_fake_guards_for_pair(
    parsed_pair: dict,
    reg_res: dict,
    w: int,
) -> dict:
    """Apply the 3 fixed test-only fake guard templates independently to a test pair's vulnerable windows."""
    pv = parsed_pair["pv"]
    ret_stmt = parsed_pair["ret_v"]
    unrel_v = parsed_pair["unrel"]["vars_v"]
    wins_v = [r["win_v"] for r in reg_res["regions"]]
    out = {}

    for tpl in FAKE_GUARD_TEMPLATES:
        new_wins = list(wins_v)
        n_reg_injected = 0
        for idx_r, reg in enumerate(reg_res["regions"]):
            span = reg["span_v"]
            cand, ins = _pick_var_and_insert_pos(pv, span, reg["center_v"], unrel_v)
            if cand is None or ins is None:
                continue
            stmt = make_fake_guard_stmt(tpl, cand["name"], ret_stmt)
            if stmt is None:
                continue
            new_wins[idx_r] = _insert_guard_in_window(pv["raw"], span, ins, stmt)
            n_reg_injected += 1
        out[tpl] = {"wins_v": new_wins, "injected": n_reg_injected > 0, "n_regions_injected": n_reg_injected}
    return out


def _random_window_spans(parsed: dict, r_count: int, w: int, rng: random.Random) -> list[list[int]]:
    n = parsed["n"]
    code = [i for i in range(max(0, parsed["sig_end"] + 1), n) if parsed["kinds"][i] is None]
    pool = code if code else list(range(max(1, n)))
    out = []
    for _ in range(r_count):
        c = rng.choice(pool)
        s, e = window_span(c, n, w)
        out.append([s, e])
    return out


def _stream_benign_reservoir(
    train_jsonl: Path,
    exclude_ids: set,
    exclude_hashes: set[str],
    project_quotas: dict[str, int],
    total_needed: int,
    seed: int = 0,
) -> tuple[dict[str, list[dict]], list[dict]]:
    """Stream `primevul_train.jsonl` with O(1) memory overhead to sample benign background functions."""
    rng = random.Random(seed)
    by_proj: dict[str, list[dict]] = defaultdict(list)
    seen_proj: Counter[str] = Counter()
    fallback: list[dict] = []
    seen_fallback = 0

    with train_jsonl.open("r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("target") != 0:
                continue
            if r.get("idx") in exclude_ids:
                continue
            func = r.get("func") or ""
            h = r.get("hash") or hashlib.sha1(func.encode("utf-8")).hexdigest()
            if h in exclude_hashes or not func:
                continue
            proj = r.get("project") or ""
            quota = project_quotas.get(proj, 0)
            rec = {"idx": r.get("idx"), "project": proj, "func": func}
            if quota > 0:
                cap = max(quota * 2 + 2, 4)
                seen_proj[proj] += 1
                bucket = by_proj[proj]
                if len(bucket) < cap:
                    bucket.append(rec)
                else:
                    j = rng.randrange(seen_proj[proj])
                    if j < cap:
                        bucket[j] = rec
            else:
                seen_fallback += 1
                if len(fallback) < total_needed:
                    fallback.append(rec)
                else:
                    j = rng.randrange(seen_fallback)
                    if j < total_needed:
                        fallback[j] = rec

    # Shuffle reservoirs deterministically
    for bucket in by_proj.values():
        rng.shuffle(bucket)
    rng.shuffle(fallback)
    return dict(by_proj), fallback


def _preparse_pair(raw_pair: dict, is_extra: bool = False) -> dict:
    func_v = raw_pair["func_v"] if not is_extra else raw_pair["v_func"]
    func_f = raw_pair["func_f"] if not is_extra else raw_pair["f_func"]
    pv = d0.parse_func_lines(func_v)
    pf = d0.parse_func_lines(func_f)
    geom = d0._line_hunk_geometry(func_v, func_f, pv, pf)
    tax_trivial = d0.taxonomy_classify(func_v, func_f)["kind"] == "trivial"
    ret_v = infer_return_stmt(func_v, pv)
    ret_f = infer_return_stmt(func_f, pf)
    unrel = find_unrelated_vars(func_v, func_f, geom, pv, pf)
    out = {
        "func_v": func_v,
        "func_f": func_f,
        "cv": len(func_v),
        "cf": len(func_f),
        "pv": pv,
        "pf": pf,
        "geom": geom,
        "tax_trivial": tax_trivial,
        "ret_v": ret_v,
        "ret_f": ret_f,
        "unrel": unrel,
        "project": raw_pair.get("project", ""),
    }
    if is_extra:
        out["pair_id"] = raw_pair["pair_id"]
        out["source"] = raw_pair["source"]
        out["pair_k"] = raw_pair.get("v_idx", 0)
    else:
        out["pair_k"] = raw_pair["pair_k"]
        out["idx_v"] = raw_pair["idx_v"]
        out["idx_f"] = raw_pair["idx_f"]
    return out


def _window_token_count(text: str) -> int:
    return len(TOKEN_RE.findall(text))


def _fit_length_only_scores(train_items: list[dict], eval_splits: list[list[dict]]) -> list[tuple[np.ndarray, np.ndarray]]:
    """Logistic regression on [log(chars+1), log(tokens+1), n_lines] fit on train `real_pair` windows."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler

    def feat(text: str) -> list[float]:
        return [
            math.log(len(text) + 1.0),
            math.log(_window_token_count(text) + 1.0),
            float(text.count("\n") + 1),
        ]

    real = [it for it in train_items if it["kind"] == "real_pair"]
    X_tr = np.array([feat(it["pos"]) for it in real] + [feat(it["neg"]) for it in real], dtype=np.float64)
    y_tr = np.array([1] * len(real) + [0] * len(real), dtype=np.int64)
    sc = StandardScaler().fit(X_tr)
    clf = LogisticRegression(max_iter=1000).fit(sc.transform(X_tr), y_tr)

    out = []
    for sp_rows in eval_splits:
        sv = np.array([float(clf.decision_function(sc.transform([feat(w) for w in r["wins_v"]])).max()) for r in sp_rows], dtype=np.float64)
        sf = np.array([float(clf.decision_function(sc.transform([feat(w) for w in r["wins_f"]])).max()) for r in sp_rows], dtype=np.float64)
        out.append((sv, sf))
    return out


def _fit_tfidf_scores(
    train_items: list[dict],
    valid_rows: list[dict],
    eval_splits: list[list[dict]],
    seed: int = 0,
) -> tuple[float, list[tuple[np.ndarray, np.ndarray]]]:
    """Word+char TF-IDF + LogisticRegression fit on train windows; choose C on valid Net@med."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import FeatureUnion
    import eval_d1_report as ed1

    real = [it for it in train_items if it["kind"] == "real_pair"]
    texts_tr = [it["pos"] for it in real] + [it["neg"] for it in real]
    y_tr = np.array([1] * len(real) + [0] * len(real), dtype=np.int64)

    vec = FeatureUnion([
        ("word", TfidfVectorizer(ngram_range=(1, 2), token_pattern=r"[A-Za-z_]\w*|\S", sublinear_tf=True, max_features=50000)),
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True, max_features=50000)),
    ])
    X_tr = vec.fit_transform(texts_tr)

    # Pre-transform each split once for fast C tuning
    def transform_split(sp_rows: list[dict]) -> tuple[object, object, list[slice], list[slice]]:
        all_v, all_f, sv_idx, sf_idx = [], [], [], []
        cv, cf = 0, 0
        for r in sp_rows:
            nv, nf = len(r["wins_v"]), len(r["wins_f"])
            all_v.extend(r["wins_v"])
            all_f.extend(r["wins_f"])
            sv_idx.append(slice(cv, cv + nv))
            sf_idx.append(slice(cf, cf + nf))
            cv += nv
            cf += nf
        return vec.transform(all_v), vec.transform(all_f), sv_idx, sf_idx

    Xv_val, Xf_val, sv_val_sl, sf_val_sl = transform_split(valid_rows)
    best_c, best_net, best_clf = TFIDF_C_GRID[0], -1e9, None
    for c_val in TFIDF_C_GRID:
        clf = LogisticRegression(C=c_val, max_iter=1000, random_state=seed).fit(X_tr, y_tr)
        dv_all = clf.decision_function(Xv_val)
        df_all = clf.decision_function(Xf_val)
        sv_va = np.array([float(dv_all[s].max()) for s in sv_val_sl], dtype=np.float64)
        sf_va = np.array([float(df_all[s].max()) for s in sf_val_sl], dtype=np.float64)
        net_val = ed1.quick_net_med(sv_va, sf_va)
        if net_val > best_net:
            best_net = net_val
            best_c = c_val
            best_clf = clf

    out = []
    for sp_rows in eval_splits:
        Xv, Xf, sv_sl, sf_sl = transform_split(sp_rows)
        dv_all = best_clf.decision_function(Xv)
        df_all = best_clf.decision_function(Xf)
        sv = np.array([float(dv_all[s].max()) for s in sv_sl], dtype=np.float64)
        sf = np.array([float(df_all[s].max()) for s in sf_sl], dtype=np.float64)
        out.append((sv, sf))
    return float(best_c), out


def score_guard_rules_on_windows(
    sp_rows: list[dict],
    ls_pair: tuple[list[list[float]], list[list[float]]] | None,
) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Score the three guard_audit.py rules directly on D1 windows (max across regions)."""
    neg_g_v, neg_g_f = [], []
    dens_v, dens_f = [], []
    ung_v, ung_f = [], []
    for idx_p, r in enumerate(sp_rows):
        for wins, spans, sc_fn_list, out_ng, out_gd, out_ug in (
            (r["wins_v"], r["spans_v"], ls_pair[0][idx_p] if ls_pair else None, neg_g_v, dens_v, ung_v),
            (r["wins_f"], r["spans_f"], ls_pair[1][idx_p] if ls_pair else None, neg_g_f, dens_f, ung_f),
        ):
            ng_regs, gd_regs, ug_regs = [], [], []
            for wt, sp in zip(wins, spans):
                if sc_fn_list is not None:
                    win_sc = sc_fn_list[sp[0]:sp[1]]
                else:
                    win_sc = [0.0] * (wt.count("\n") + 1)
                if len(win_sc) < wt.count("\n") + 1:
                    win_sc = list(win_sc) + [0.0] * ((wt.count("\n") + 1) - len(win_sc))
                rec = ga.audit(wt, win_sc, k=5)
                v_map = ga.variants(rec, max(win_sc) if win_sc else 0.0)
                ng_regs.append(float(v_map["neg_guard_count"]))
                gd_regs.append(float(v_map["guard_density"]))
                ug_regs.append(float(v_map["unguarded_max"]))
            out_ng.append(max(ng_regs))
            out_gd.append(max(gd_regs))
            out_ug.append(max(ug_regs))
    return {
        "neg_guard_count": (np.array(neg_g_v, dtype=np.float64), np.array(neg_g_f, dtype=np.float64)),
        "guard_density": (np.array(dens_v, dtype=np.float64), np.array(dens_f, dtype=np.float64)),
        "unguarded_max": (np.array(ung_v, dtype=np.float64), np.array(ung_f, dtype=np.float64)),
    }


def compute_window_baselines_for_w(
    w: int,
    train_items: list[dict],
    valid_rows: list[dict],
    test_rows: list[dict],
    post148_rows: list[dict],
    line_scores_valid: tuple[list[list[float]], list[list[float]]] | None = None,
    line_scores_test: tuple[list[list[float]], list[list[float]]] | None = None,
    line_scores_post148: tuple[list[list[float]], list[list[float]]] | None = None,
    seed: int = 0,
) -> dict:
    """Compute all CPU baselines on the exact same windows & max-over-regions rule."""
    splits = [valid_rows, test_rows, post148_rows]
    split_names = ("valid", "test", "post148")
    lscores_map = {
        "valid": line_scores_valid,
        "test": line_scores_test,
        "post148": line_scores_post148,
    }

    res: dict[str, dict] = {sp: {} for sp in split_names}
    # 1. chars_shorter and tokens_shorter
    for sp_name, sp_rows in zip(split_names, splits):
        ch_v = np.array([max(-len(wt) for wt in r["wins_v"]) for r in sp_rows], dtype=np.float64)
        ch_f = np.array([max(-len(wt) for wt in r["wins_f"]) for r in sp_rows], dtype=np.float64)
        tk_v = np.array([max(-_window_token_count(wt) for wt in r["wins_v"]) for r in sp_rows], dtype=np.float64)
        tk_f = np.array([max(-_window_token_count(wt) for wt in r["wins_f"]) for r in sp_rows], dtype=np.float64)
        res[sp_name]["chars_shorter"] = (ch_v, ch_f)
        res[sp_name]["tokens_shorter"] = (tk_v, tk_f)

    # 2. length_only LR
    lo_splits = _fit_length_only_scores(train_items, splits)
    for sp_name, pair_sc in zip(split_names, lo_splits):
        res[sp_name]["length_only"] = pair_sc

    # 3. TF-IDF LR (C tuned on valid)
    best_c, tf_splits = _fit_tfidf_scores(train_items, valid_rows, splits, seed=seed)
    for sp_name, pair_sc in zip(split_names, tf_splits):
        res[sp_name]["tfidf_lr"] = pair_sc

    # 4. guard_audit.py rules directly on the windows (aggregated by max across regions)
    for sp_name, sp_rows in zip(split_names, splits):
        res[sp_name].update(score_guard_rules_on_windows(sp_rows, lscores_map[sp_name]))

    return {
        "w": w,
        "tfidf_best_c": best_c,
        "valid_has_real_5a": lscores_map["valid"] is not None,
        "scores": res,
    }


def _save_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--primevul", default=str(REPO / "data" / "primevul"))
    ap.add_argument("--post148", default=str(EXP5 / "inputs" / "post_cutoff_148_pairs.jsonl"))
    ap.add_argument("--test_5a", default=str(paths.run_dir("eval_pv1_best") / "primevul_pair_lines.jsonl"))
    ap.add_argument("--post148_5a", default=str(paths.run_dir("b1_modernbert_pv1") / "extra_pair_lines.jsonl"))
    ap.add_argument("--valid_5a", default=None, help="Optional eval_pv1_best valid line scores JSONL from Colab")
    ap.add_argument("--data_out", default=str(REPO / "data" / "d1_windows"))
    ap.add_argument("--out", default=str(paths.run_dir("d1_cpu_baselines")))
    ap.add_argument("--make_tar", default=str(REPO / "data" / "d1_windows.tar.gz"))
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    import eval_d1_report as ed1

    t0 = time.time()
    pv_dir = Path(args.primevul)
    data_out = Path(args.data_out)
    out_dir = Path(args.out)
    data_out.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    print("[1/5] Loading paired splits & 5a line scores...", flush=True)
    raw_train = d0.load_primevul_pairs(pv_dir, "train")
    raw_valid = d0.load_primevul_pairs(pv_dir, "valid")
    raw_test = d0.load_primevul_pairs(pv_dir, "test")
    p148_pairs = load_extra_pairs(args.post148)

    test_sv, test_sf = d0.align_pair_line_scores(raw_test, Path(args.test_5a), "eval_pv1_best(test)", print)
    p148_raw_d0 = [
        {"pair_id": p["pair_id"], "func_v": p["v_func"], "func_f": p["f_func"]}
        for p in p148_pairs
    ]
    p148_sv, p148_sf = d0.align_post148_scores(p148_raw_d0, Path(args.post148_5a), print)
    valid_sv, valid_sf = (None, None)
    if args.valid_5a and os.path.exists(args.valid_5a):
        valid_sv, valid_sf = d0.align_pair_line_scores(raw_valid, Path(args.valid_5a), "eval_pv1_best(valid)", print)

    print(f"[2/5] Preparsing {len(raw_train)} train / {len(raw_valid)} valid / {len(raw_test)} test / {len(p148_pairs)} post148 ({time.time() - t0:.1f}s)...", flush=True)
    parsed_train = [_preparse_pair(p, is_extra=False) for p in raw_train]
    parsed_valid = [_preparse_pair(p, is_extra=False) for p in raw_valid]
    parsed_test = [_preparse_pair(p, is_extra=False) for p in raw_test]
    parsed_p148 = [_preparse_pair(p, is_extra=True) for p in p148_pairs]

    # Mark seen_project on test using train pairs (consistent with probe_llm_t1)
    train_projects = {p["project"] for p in parsed_train if p["project"]}
    for p in parsed_test:
        p["seen_project"] = bool(p["project"] and p["project"] in train_projects)

    # Stream primevul_train.jsonl once for benign_bg pool (<= 1 per non-trivial train pair, preferring matching project)
    print(f"[3/5] Streaming primevul_train.jsonl for benign_bg reservoir ({time.time() - t0:.1f}s)...", flush=True)
    exclude_ids = set()
    exclude_hashes: set[str] = set()
    for plist in (raw_train, raw_valid, raw_test):
        for r in plist:
            exclude_ids.add(r["idx_v"])
            exclude_ids.add(r["idx_f"])
            exclude_hashes.add(hashlib.sha1(r["func_v"].encode("utf-8")).hexdigest())
            exclude_hashes.add(hashlib.sha1(r["func_f"].encode("utf-8")).hexdigest())

    nontriv_flags_train = [(not p["tax_trivial"]) and (p["geom"]["n_hunks"] > 0) for p in parsed_train]
    proj_quotas: Counter[str] = Counter(p["project"] for p, nt in zip(parsed_train, nontriv_flags_train) if nt and p["project"])
    n_train_nontriv = sum(nontriv_flags_train)
    by_proj_pool, fallback_pool = _stream_benign_reservoir(
        pv_dir / "primevul_train.jsonl", exclude_ids, exclude_hashes, dict(proj_quotas), n_train_nontriv + 500, seed=args.seed,
    )

    # Pre-assign benign function + AST sink line per non-trivial train pair (shared across W for consistency)
    rng_bg = random.Random(args.seed + 101)
    proj_cursors: Counter[str] = Counter()
    fb_cursor = 0
    bg_assignments: dict[int, dict] = {}
    same_proj_matches = 0
    for p, nt in zip(parsed_train, nontriv_flags_train):
        if not nt:
            continue
        proj = p["project"]
        cand = None
        same_proj = False
        bucket = by_proj_pool.get(proj, [])
        while proj_cursors[proj] < len(bucket):
            item = bucket[proj_cursors[proj]]
            proj_cursors[proj] += 1
            pb = d0.parse_func_lines(item["func"])
            sinks = d0.extract_ast_sinks(pb)
            if sinks:
                cand = (item, pb, rng_bg.choice(sinks))
                same_proj = True
                break
        if cand is None:
            while fb_cursor < len(fallback_pool):
                item = fallback_pool[fb_cursor]
                fb_cursor += 1
                pb = d0.parse_func_lines(item["func"])
                sinks = d0.extract_ast_sinks(pb)
                if sinks:
                    cand = (item, pb, rng_bg.choice(sinks))
                    break
        if cand is not None:
            item, pb, sink_line = cand
            if same_proj:
                same_proj_matches += 1
            bg_assignments[p["pair_k"]] = {
                "pb": pb,
                "sink_line": sink_line,
                "same_project": same_proj,
                "project": item["project"],
            }

    audit: dict[str, dict] = {}
    baseline_summaries: dict[int, dict] = {}

    for w in WINDOWS:
        print(f"[4/5] Building W={w} windows, counterfactuals & baselines ({time.time() - t0:.1f}s)...", flush=True)
        wdir = data_out / f"w{w}"
        wdir.mkdir(parents=True, exist_ok=True)

        # --- TRAIN ---
        real_items: list[dict] = []
        sym_items: list[dict] = []
        partial_items: list[dict] = []
        rw_pos_all: list[dict] = []
        rw_neg_all: list[dict] = []
        bg_items: list[dict] = []

        dropped_trivial_train = 0
        dropped_decl_regions = 0
        for p in parsed_train:
            rr = extract_pair_regions(
                p["func_v"], p["func_f"], w, p["pv"], p["pf"], p["geom"], tax_trivial=p["tax_trivial"]
            )
            if rr["is_trivial"]:
                dropped_trivial_train += 1
                continue
            regs = rr["regions"]
            non_decl = [rg for rg in regs if not rg["is_decl_only"]]
            if non_decl and len(non_decl) < len(regs):
                dropped_decl_regions += len(regs) - len(non_decl)
                regs = non_decl

            ret_ok = (p["ret_v"] is not None) and (p["ret_v"] == p["ret_f"])
            ret_stmt = p["ret_v"]
            unrel_both = p["unrel"]["vars_both"]
            float_vars = p["unrel"]["float_vars"]

            for reg_idx, rg in enumerate(regs):
                real_items.append({
                    "kind": "real_pair",
                    "pair_k": p["pair_k"],
                    "reg_idx": reg_idx,
                    "pos": rg["win_v"],
                    "neg": rg["win_f"],
                })

                # Symmetric unrelated-var guard inserted into BOTH win_v (label 1) and win_f (label 0)
                if ret_ok and unrel_both:
                    u, ins_v, ins_f = _pick_sym_var_and_insert_pos(
                        p["pv"], p["pf"], rg["span_v"], rg["span_f"], rg["center_v"], rg["center_f"], unrel_both
                    )
                    if u is not None and ins_v is not None and ins_f is not None:
                        stmt = make_train_guard_stmt(u, ret_stmt, p["pair_k"] + reg_idx)
                        sym_items.append({
                            "kind": "sym_unrelated_guard",
                            "pair_k": p["pair_k"],
                            "reg_idx": reg_idx,
                            "pos": _insert_guard_in_window(p["pv"]["raw"], rg["span_v"], ins_v, stmt),
                            "neg": _insert_guard_in_window(p["pf"]["raw"], rg["span_f"], ins_f, stmt),
                        })

                # Partial guard from added compound conditions in win_f
                f_span_s, f_span_e = rg["span_f"]
                for fi in rg["f_lines"]:
                    if f_span_s <= fi < f_span_e and d0.is_guard_code(p["pf"]["clean"][fi]):
                        part_line = make_partial_guard_line(p["pf"]["raw"][fi])
                        if part_line is not None:
                            local_lines = list(p["pf"]["raw"][f_span_s:f_span_e])
                            local_lines[fi - f_span_s] = part_line
                            partial_items.append({
                                "kind": "partial_guard",
                                "pair_k": p["pair_k"],
                                "reg_idx": reg_idx,
                                "pos": "\n".join(local_lines),
                                "neg": rg["win_f"],
                            })
                            break

                # Safe condition rewrites collected from BOTH win_v (label 1) and win_f (label 0)
                v_span_s, v_span_e = rg["span_v"]
                for vi in range(max(v_span_s, p["pv"]["sig_end"] + 1), min(v_span_e, p["pv"]["n"])):
                    if p["pv"]["kinds"][vi] is None and d0.is_guard_code(p["pv"]["clean"][vi]):
                        for subtype, rw_line in rewrite_condition_safe(p["pv"]["raw"][vi], float_vars):
                            loc = list(p["pv"]["raw"][v_span_s:v_span_e])
                            loc[vi - v_span_s] = rw_line
                            rw_pos_all.append({
                                "kind": "rewrite_pos", "subtype": subtype,
                                "pair_k": p["pair_k"], "text": "\n".join(loc), "label": 1,
                            })
                for fi in range(max(f_span_s, p["pf"]["sig_end"] + 1), min(f_span_e, p["pf"]["n"])):
                    if p["pf"]["kinds"][fi] is None and d0.is_guard_code(p["pf"]["clean"][fi]):
                        for subtype, rw_line in rewrite_condition_safe(p["pf"]["raw"][fi], float_vars):
                            loc = list(p["pf"]["raw"][f_span_s:f_span_e])
                            loc[fi - f_span_s] = rw_line
                            rw_neg_all.append({
                                "kind": "rewrite_neg", "subtype": subtype,
                                "pair_k": p["pair_k"], "text": "\n".join(loc), "label": 0,
                            })

            # <= 1 benign_bg window per non-trivial train pair
            bg_info = bg_assignments.get(p["pair_k"])
            if bg_info is not None:
                pb = bg_info["pb"]
                sp_bg = window_span(bg_info["sink_line"], pb["n"], w)
                bg_items.append({
                    "kind": "benign_bg",
                    "pair_k": p["pair_k"],
                    "same_project": bg_info["same_project"],
                    "text": _slice_lines(pb["raw"], sp_bg),
                    "label": 0,
                })

        # Balance rewrites 1:1 per subtype between label 1 and label 0
        rng_rw = random.Random(args.seed + w)
        balanced_rw: list[dict] = []
        rw_counts = {}
        for sub in ("flip_cmp", "double_neg"):
            ps = [x for x in rw_pos_all if x["subtype"] == sub]
            ns = [x for x in rw_neg_all if x["subtype"] == sub]
            rng_rw.shuffle(ps)
            rng_rw.shuffle(ns)
            k_sub = min(len(ps), len(ns))
            balanced_rw.extend(ps[:k_sub])
            balanced_rw.extend(ns[:k_sub])
            rw_counts[sub] = {"pos_avail": len(ps), "neg_avail": len(ns), "balanced_each": k_sub}

        train_items = real_items + sym_items + partial_items + balanced_rw + bg_items
        _save_jsonl(wdir / "train_items.jsonl", train_items)

        # --- EVAL SPLITS: VALID, TEST, POST148 ---
        def build_eval_rows(
            parsed_list: list[dict],
            ls_pair: tuple[list[list[float]], list[list[float]]] | None,
            is_test: bool = False,
            is_extra: bool = False,
        ) -> list[dict]:
            rows = []
            for idx_p, p in enumerate(parsed_list):
                rr = extract_pair_regions(
                    p["func_v"], p["func_f"], w, p["pv"], p["pf"], p["geom"], tax_trivial=p["tax_trivial"]
                )
                spans_v = [list(rg["span_v"]) for rg in rr["regions"]]
                spans_f = [list(rg["span_f"]) for rg in rr["regions"]]
                wins_v = [rg["win_v"] for rg in rr["regions"]]
                wins_f = [rg["win_f"] for rg in rr["regions"]]
                row = {
                    "pair_k": p["pair_k"],
                    "is_trivial": rr["is_trivial"],
                    "is_single_hunk": rr["is_single_hunk"],
                    "n_hunks": rr["n_hunks"],
                    "cv": p["cv"],
                    "cf": p["cf"],
                    "wins_v": wins_v,
                    "wins_f": wins_f,
                    "spans_v": spans_v,
                    "spans_f": spans_f,
                }
                if is_extra:
                    row["pair_id"] = p["pair_id"]
                    row["source"] = p["source"]
                if "seen_project" in p:
                    row["seen_project"] = p["seen_project"]
                if ls_pair is not None:
                    row["bg_wins_v"] = build_bg_windows_from_lines(p["func_v"], ls_pair[0][idx_p], [(s[0], s[1]) for s in spans_v], w, max_k=BG_MAX_K)
                    row["bg_wins_f"] = build_bg_windows_from_lines(p["func_f"], ls_pair[1][idx_p], [(s[0], s[1]) for s in spans_f], w, max_k=BG_MAX_K)
                if is_test:
                    row["func_v"] = p["func_v"]
                    row["func_f"] = p["func_f"]
                    fg_res = inject_fake_guards_for_pair(p, rr, w)
                    row["fake_guards"] = fg_res
                    r_count = len(spans_v)
                    row["rand_spans_v"] = [
                        _random_window_spans(p["pv"], r_count, w, random.Random(f"d1_rand_v_w{w}_s{sd}_k{p['pair_k']}"))
                        for sd in range(RAND_SEEDS)
                    ]
                    row["rand_spans_f"] = [
                        _random_window_spans(p["pf"], r_count, w, random.Random(f"d1_rand_f_w{w}_s{sd}_k{p['pair_k']}"))
                        for sd in range(RAND_SEEDS)
                    ]
                rows.append(row)
            return rows

        valid_rows = build_eval_rows(parsed_valid, (valid_sv, valid_sf) if valid_sv else None, is_test=False)
        test_rows = build_eval_rows(parsed_test, (test_sv, test_sf), is_test=True)
        post148_rows = build_eval_rows(parsed_p148, (p148_sv, p148_sf), is_extra=True)

        _save_jsonl(wdir / "valid_pairs.jsonl", valid_rows)
        _save_jsonl(wdir / "test_pairs.jsonl", test_rows)
        _save_jsonl(wdir / "post148_pairs.jsonl", post148_rows)

        # Fake-guard & counterfactual stats
        fg_inj = {tpl: sum(1 for r in test_rows if r["fake_guards"][tpl]["injected"]) for tpl in FAKE_GUARD_TEMPLATES}
        audit[f"w{w}"] = {
            "w": w,
            "train_pairs_total": len(parsed_train),
            "train_pairs_kept": len(parsed_train) - dropped_trivial_train,
            "train_trivial_dropped": dropped_trivial_train,
            "train_decl_regions_dropped": dropped_decl_regions,
            "train_items_by_kind": {
                "real_pair": len(real_items),
                "sym_unrelated_guard": len(sym_items),
                "partial_guard": len(partial_items),
                "rewrite_each": len(balanced_rw) // 2,
                "rewrite_subtypes": rw_counts,
                "benign_bg": len(bg_items),
                "benign_bg_same_project": sum(1 for x in bg_items if x["same_project"]),
            },
            "valid_pairs": len(valid_rows),
            "valid_trivial": sum(1 for r in valid_rows if r["is_trivial"]),
            "test_pairs": len(test_rows),
            "test_trivial": sum(1 for r in test_rows if r["is_trivial"]),
            "test_single_hunk": sum(1 for r in test_rows if r["is_single_hunk"]),
            "test_fake_guard_injected": fg_inj,
            "post148_pairs": len(post148_rows),
        }

        # CPU baselines for W
        bl = compute_window_baselines_for_w(
            w, train_items, valid_rows, test_rows, post148_rows,
            line_scores_valid=(valid_sv, valid_sf) if valid_sv else None,
            line_scores_test=(test_sv, test_sf),
            line_scores_post148=(p148_sv, p148_sf),
            seed=args.seed,
        )

        # Evaluate & save per-split baseline scores + aggregate metrics
        w_summary = {"w": w, "tfidf_best_c": bl["tfidf_best_c"], "valid_has_real_5a": bl["valid_has_real_5a"], "splits": {}}
        for sp_name, sp_rows in (("valid", valid_rows), ("test", test_rows), ("post148", post148_rows)):
            cv_full = np.array([r["cv"] for r in sp_rows], dtype=np.float64)
            cf_full = np.array([r["cf"] for r in sp_rows], dtype=np.float64)
            cv_win = np.array([max(len(wt) for wt in r["wins_v"]) for r in sp_rows], dtype=np.float64)
            cf_win = np.array([max(len(wt) for wt in r["wins_f"]) for r in sp_rows], dtype=np.float64)
            masks = (
                ed1.extra_pair_masks([r["source"] for r in sp_rows], cv_full, cf_full)
                if sp_name == "post148"
                else ed1.d1_pair_masks(sp_rows)
            )

            sp_bl_export = {name: {"sv": [round(float(x), 6) for x in sv], "sf": [round(float(x), 6) for x in sf]}
                            for name, (sv, sf) in bl["scores"][sp_name].items()}
            (wdir / f"{sp_name}_baselines.json").write_text(json.dumps(sp_bl_export), encoding="utf-8")

            sp_metrics = {}
            for name, (sv, sf) in bl["scores"][sp_name].items():
                sp_metrics[name] = ed1.evaluate_baseline_arm(sv, sf, cv_win, cf_win, cv_full, cf_full, masks, seed=args.seed)
            w_summary["splits"][sp_name] = sp_metrics

        baseline_summaries[w] = w_summary

    # Write combined CPU summary + markdown into paths.run_dir("d1_cpu_baselines")
    (out_dir / "d1_data_audit.json").write_text(json.dumps(audit, indent=1, ensure_ascii=False), encoding="utf-8")
    (out_dir / "d1_cpu_baselines.json").write_text(json.dumps(baseline_summaries, indent=1, ensure_ascii=False), encoding="utf-8")
    md = ed1.format_cpu_baselines_md(audit, baseline_summaries)
    (out_dir / "d1_cpu_baselines.md").write_text(md, encoding="utf-8")
    print(md, flush=True)

    if args.make_tar:
        tar_path = Path(args.make_tar)
        tar_path.parent.mkdir(parents=True, exist_ok=True)
        with tarfile.open(tar_path, "w:gz") as tf:
            for item in sorted(data_out.iterdir()):
                tf.add(item, arcname=item.name)
        sz_mb = tar_path.stat().st_size / (1024 * 1024)
        print(f"[5/5] Packed {tar_path} ({sz_mb:.2f} MB) in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
