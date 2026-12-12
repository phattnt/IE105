"""D0 CPU audit (0 CU, stdlib only) for the local-verification hypothesis (H7).

Measurements across PrimeVul train / valid / test paired splits and post_cutoff_148_pairs:
  1. Patch taxonomy, hunk count, patch span, and added-guard presence.
  2. Line distance from an added guard to the first statement using a guarded variable.
  3. Unit comparison (fixed W-line window vs backward slice from a sink / variable use);
     unit, W, and local-pair definition are selected strictly on train + valid.
  4. Intra-procedural Z3 constraint potential (constants / local sizes only vs external).
  5. Anchor coverage on valid/test/148 pairs (split by changed vs add_only) using NMS r=3
     for eval_pv1_best, pv1_anch, syntactic AST sinks, 5a-ranked AST sinks, longest, random.

Outputs are written via paths.run_dir("d0_audit") -> thu_nghiem/5j_phan_tai_cho/results/d0_audit/.
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import random
import re
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

EXP5 = Path(__file__).resolve().parent
REPO = EXP5.parent.parent
sys.path.insert(0, str(EXP5))

import paths  # noqa: E402
from clean_diff_labels import baseline_line_scores, diverse_topk_order, first_hit_ranks  # noqa: E402
from eval_primevul import diff_flaw_lines, diff_flaw_lines_anchored  # noqa: E402
from label_noise import line_kinds, split_code_comments  # noqa: E402
from patch_taxonomy import KEYWORDS as TAX_KEYWORDS  # noqa: E402
from patch_taxonomy import classify as taxonomy_classify  # noqa: E402

WINDOWS = (11, 15, 21, 31, 41)
ANCHOR_KS = (1, 3, 5, 10)
SLICE_MAX_HOPS = 3
SLICE_MAX_BODY_LINES = 32

KEYWORDS = TAX_KEYWORDS | {
    "NULL", "nullptr", "EOF", "true", "false", "restrict", "constexpr", "noexcept",
    "alignof", "decltype", "static_assert", "int8", "int16", "int32", "int64",
    "uint8", "uint16", "uint32", "uint64", "BOOL", "DWORD", "WORD", "BYTE",
    "gboolean", "gint", "guint", "gchar", "guchar", "gsize", "gpointer",
    "ssize_t", "size_t", "ptrdiff_t", "intptr_t", "uintptr_t",
}
STD_LIMITS = {
    "INT_MAX", "INT_MIN", "UINT_MAX", "LONG_MAX", "LONG_MIN", "ULONG_MAX",
    "LLONG_MAX", "LLONG_MIN", "ULLONG_MAX", "SIZE_MAX", "SSIZE_MAX",
    "SHRT_MAX", "SHRT_MIN", "USHRT_MAX", "CHAR_BIT", "UCHAR_MAX",
    "INT32_MAX", "INT32_MIN", "UINT32_MAX", "INT64_MAX", "INT64_MIN", "UINT64_MAX",
}
TYPE_TOKENS = {
    "void", "char", "short", "int", "long", "float", "double", "signed", "unsigned",
    "bool", "const", "volatile", "static", "register", "struct", "union", "enum",
    "size_t", "ssize_t", "int8_t", "int16_t", "int32_t", "int64_t",
    "uint8_t", "uint16_t", "uint32_t", "uint64_t", "intptr_t", "uintptr_t",
    "off_t", "loff_t", "gfp_t", "u8", "u16", "u32", "u64", "s8", "s16", "s32", "s64",
    "gboolean", "gint", "guint", "gchar", "guchar", "gsize", "gpointer",
    "BOOL", "DWORD", "WORD", "BYTE", "auto", "inline",
}

GUARD_LINE_RE = re.compile(
    r"^\s*(?:\}?\s*else\s+)?(?:if|while)\s*\(|\?"
    r"|^\s*(?:assert|ASSERT|BUG_ON|BUG_ON_ONCE|WARN_ON|WARN_ON_ONCE|CHECK|DCHECK|"
    r"g_assert|g_return_if_fail|g_return_val_if_fail|av_assert\d?|Q_ASSERT|"
    r"RETURN_IF|TF_RETURN_IF|OP_REQUIRES|ensure|EXPECT\w*|unlikely|likely)\s*\("
    r"|^\s*return\b[^;]*(?:\bif\b|\?)"
)
EARLY_EXIT_RE = re.compile(
    r"\b(?:return|goto|break|continue|abort|exit|_exit)\b"
    r"|^\s*(?:assert|ASSERT|BUG_ON|BUG_ON_ONCE|WARN_ON|CHECK|DCHECK|g_assert|"
    r"g_return_if_fail|g_return_val_if_fail|av_assert\d?|Q_ASSERT|RETURN_IF)\b"
)
IDENT_RE = re.compile(r"[A-Za-z_]\w*")
CHAIN_RE = re.compile(r"[A-Za-z_]\w*(?:\s*(?:\.|->)\s*[A-Za-z_]\w*)+")
CALL_RE = re.compile(r"([A-Za-z_]\w*)\s*\(")
PLAIN_IDENT_RE = re.compile(r"(?<![\w.>])([A-Za-z_]\w*)(?!\s*\()")
LOCAL_ARRAY_DECL_RE = re.compile(
    r"^\s*(?:const\s+|static\s+|unsigned\s+|signed\s+|struct\s+)*[A-Za-z_]\w*\s+([A-Za-z_]\w*)\s*\[\s*([^\]]+)\s*\]"
)
LOCAL_CONST_DECL_RE = re.compile(
    r"^\s*(?:const\s+|static\s+|unsigned\s+|signed\s+)*(?:int|long|short|char|size_t|ssize_t|uint\d+_t|int\d+_t|u\d+|s\d+)\s+"
    r"([A-Za-z_]\w*)\s*=\s*([^;]+);"
)
SENSITIVE_CALL_RE = re.compile(
    r"\b(?:memcpy|memmove|memset|memcmp|bcopy|strcpy|strncpy|strcat|strncat|strlcpy|strlcat|"
    r"sprintf|snprintf|vsprintf|vsnprintf|sscanf|fscanf|scanf|gets|fgets|read|recv|recvfrom|"
    r"copy_from_user|copy_to_user|malloc|calloc|realloc|free|kfree|vfree|kmalloc|kzalloc|"
    r"krealloc|vmalloc|g_free|g_malloc|g_realloc|av_free|av_malloc|av_mallocz|strlen|strnlen|"
    r"atoi|strtol|strtoul|strtoll|mutex_unlock|spin_unlock|fclose|close)\s*\("
    r"|\b\w*(?:_alloc|_free|_put|_unref|_copy|_read|_write)\s*\("
)
ARRAY_USE_RE = re.compile(r"[A-Za-z_]\w*\s*\[[^\]]+\]")
UNARY_DEREF_RE = re.compile(r"(?:^|[=(\[,!&|?:+\-*/]\s*|\breturn\s+)\*[A-Za-z_(\[]")
DIV_NONCONST_RE = re.compile(r"(?:/|%)\s*(?![0-9]+(?:\s*[;),\]]|$))[A-Za-z_(]")
DECL_ONLY_RE = re.compile(
    r"^\s*(?:const\s+|static\s+|volatile\s+|register\s+|struct\s+|union\s+|enum\s+|unsigned\s+|signed\s+)*"
    r"(?:void|char|short|int|long|float|double|bool|size_t|ssize_t|uint\d+_t|int\d+_t|u\d+|s\d+|"
    r"uintptr_t|intptr_t|off_t|loff_t|gboolean|gint|guint|gchar|gsize|gpointer|BOOL|DWORD|WORD|BYTE|"
    r"struct\s+[A-Za-z_]\w*)\s*(?:\*+\s*)?[A-Za-z_]\w*(?:\s*\[\s*[^;\]]*\s*\])?\s*(?:=\s*[^;]+)?;\s*$"
)
DECL_PLAIN_ARRAY_RE = re.compile(
    r"^\s*(?:const\s+|static\s+|unsigned\s+|signed\s+)*[A-Za-z_]\w*\s+[A-Za-z_]\w*\s*\[\s*[^;\]]*\s*\]\s*(?:=\s*[^;]+)?;\s*$"
)
NUM_LIT_RE = re.compile(r"^(?:0[xX][0-9a-fA-F]+|0[bB][01]+|\d+)[uUlL]*$|^'(?:\\.|[^'\\])'$")


def load_jsonl(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh]


def strip_comments_and_strings(func: str) -> list[str]:
    """Per-line C/C++ text with comments removed and string/char literal bodies blanked."""
    out: list[list[str]] = [[]]
    i, n, state = 0, len(func), None  # None, 'block', 'line', '"', "'"
    while i < n:
        ch = func[i]
        if ch == "\n":
            if state == "line":
                state = None
            out.append([])
            i += 1
            continue
        if state in ("block", "line"):
            if state == "block" and func.startswith("*/", i):
                state = None
                i += 2
            else:
                i += 1
            continue
        if state in ('"', "'"):
            if ch == "\\" and i + 1 < n and func[i + 1] != "\n":
                i += 2
                continue
            if ch == state:
                out[-1].append(ch)
                state = None
            i += 1
            continue
        if func.startswith("/*", i) or func.startswith("//", i):
            state = "block" if func[i + 1] == "*" else "line"
            i += 2
            continue
        if ch in "\"'":
            state = ch
            out[-1].append(ch)
            i += 1
            continue
        out[-1].append(ch)
        i += 1
    return ["".join(chars) for chars in out]


def parse_func_lines(func: str) -> dict:
    """Precompute comment/string-cleaned lines, trivial kinds, brace depth, and signature span."""
    raw_lines = func.split("\n")
    code_only = [c for c, _ in split_code_comments(func)]
    clean_lines = strip_comments_and_strings(func)
    kinds = line_kinds(func)
    n = len(raw_lines)
    depth_before: list[int] = []
    depth_after: list[int] = []
    d = 0
    sig_end = 0
    found_open = False
    for i, cl in enumerate(clean_lines):
        depth_before.append(d)
        for ch in cl:
            if ch == "{":
                if not found_open:
                    sig_end = i
                    found_open = True
                d += 1
            elif ch == "}":
                d = max(0, d - 1)
        depth_after.append(d)
    if not found_open:
        sig_end = min(1, max(0, n - 1))
    return {
        "n": n,
        "raw": raw_lines,
        "code": code_only,
        "clean": clean_lines,
        "kinds": kinds,
        "depth_before": depth_before,
        "depth_after": depth_after,
        "sig_end": sig_end,
    }


def _is_macro_const(ident: str) -> bool:
    return len(ident) > 1 and ident == ident.upper() and any("A" <= ch <= "Z" for ch in ident)


def extract_var_refs(text: str) -> tuple[set[str], set[str]]:
    """Return `(exact_refs, base_idents)` excluding C keywords, macros, numbers, and function call names."""
    exact: set[str] = set()
    bases: set[str] = set()
    for m in CHAIN_RE.finditer(text):
        chain = re.sub(r"\s+", "", m.group(0))
        root = chain.split(".", 1)[0].split("->", 1)[0]
        if root in KEYWORDS or _is_macro_const(root):
            continue
        # Exclude chains followed immediately by '(' (method calls)
        after = text[m.end():].lstrip()
        if after.startswith("("):
            bases.add(root)
            continue
        exact.add(chain)
        bases.add(root)
    for m in PLAIN_IDENT_RE.finditer(text):
        ident = m.group(1)
        if ident in KEYWORDS or ident in STD_LIMITS or _is_macro_const(ident) or ident[0].isdigit():
            continue
        exact.add(ident)
        bases.add(ident)
    return exact, bases


def extract_guard_condition(line: str) -> str:
    """Extract the parenthesized condition expression from an if/while/assert/?: guard line."""
    s = line.strip()
    m = re.search(
        r"(?:\b(?:if|while|assert|ASSERT|BUG_ON|BUG_ON_ONCE|WARN_ON|WARN_ON_ONCE|CHECK|DCHECK|"
        r"g_assert|g_return_if_fail|g_return_val_if_fail|av_assert\d?|Q_ASSERT|"
        r"RETURN_IF|TF_RETURN_IF|OP_REQUIRES|ensure|EXPECT\w*|unlikely|likely)\s*)\(",
        s,
    )
    if m:
        start = m.end()
        depth = 1
        i = start
        while i < len(s) and depth > 0:
            if s[i] == "(":
                depth += 1
            elif s[i] == ")":
                depth -= 1
                if depth == 0:
                    return s[start:i].strip()
            i += 1
        return s[start:].strip()
    if "?" in s:
        return s.split("?", 1)[0].strip()
    return s


def is_guard_code(clean_line: str) -> bool:
    s = clean_line.strip()
    if not s:
        return False
    return bool(GUARD_LINE_RE.search(s))


def extract_ast_sinks(parsed: dict) -> list[int]:
    """Heuristic syntactic sink lines in a function (0-based line indices)."""
    sinks: list[int] = []
    n = parsed["n"]
    sig_end = parsed["sig_end"]
    for i in range(sig_end + 1, n):
        if parsed["kinds"][i] is not None:
            continue
        cl = parsed["clean"][i].strip()
        if not cl or cl.startswith("#") or is_guard_code(cl):
            continue
        # Plain declaration without dangerous call / deref is not a sink
        is_plain_decl = bool(DECL_ONLY_RE.match(cl)) or bool(DECL_PLAIN_ARRAY_RE.match(cl))
        has_call = bool(SENSITIVE_CALL_RE.search(cl))
        if is_plain_decl and not has_call and "->" not in cl and "*" not in cl.split("=", 1)[-1]:
            continue
        if has_call:
            sinks.append(i)
            continue
        if ARRAY_USE_RE.search(cl) and not DECL_PLAIN_ARRAY_RE.match(cl):
            sinks.append(i)
            continue
        if "->" in cl or UNARY_DEREF_RE.search(cl):
            sinks.append(i)
            continue
        if DIV_NONCONST_RE.search(cl):
            sinks.append(i)
            continue
    return sinks


def _expand_multiline_stmt(parsed: dict, idx: int, max_span: int = 4) -> list[int]:
    """If `idx` opens an unclosed condition or multi-line statement, include continuation lines."""
    lines = [idx]
    cl = parsed["clean"][idx]
    paren = cl.count("(") - cl.count(")")
    s = cl.strip()
    i = idx
    while i + 1 < parsed["n"] and len(lines) < max_span:
        if paren > 0 or s.endswith(("&&", "||", ",", "\\", "?", ":")):
            i += 1
            if parsed["kinds"][i] is None:
                lines.append(i)
            nxt = parsed["clean"][i]
            paren += nxt.count("(") - nxt.count(")")
            s = nxt.strip()
            if s.endswith((";", "{", "}")) and paren <= 0:
                break
        else:
            break
    return lines


def _extract_lvalue_defs(clean_line: str) -> tuple[set[str], set[str]]:
    """Variables defined, declared, or mutated on `clean_line`."""
    exact_defs: set[str] = set()
    base_defs: set[str] = set()
    s = clean_line.strip()
    if not s or is_guard_code(s):
        return exact_defs, base_defs

    # Assignments (=, +=, -=, *=, /=, &=, |=, <<=, >>=) not == / != / <= / >=
    for m in re.finditer(r"(?<![!<>=])=(?!=)", s):
        lhs = s[:m.start()]
        # Take the last statement fragment if multiple statements on one line
        lhs = lhs.split(";")[-1].strip()
        ex, bs = extract_var_refs(lhs)
        exact_defs |= ex
        base_defs |= bs
        break

    # Increment / decrement
    for m in re.finditer(r"(?:\+\+|--)\s*([A-Za-z_]\w*(?:\s*(?:->|\.)\s*[A-Za-z_]\w*)*)|([A-Za-z_]\w*(?:\s*(?:->|\.)\s*[A-Za-z_]\w*)*)\s*(?:\+\+|--)", s):
        tok = (m.group(1) or m.group(2) or "").replace(" ", "")
        if tok and tok.split(".")[0].split("->")[0] not in KEYWORDS:
            exact_defs.add(tok)
            base_defs.add(tok.split(".")[0].split("->")[0])

    # Local declarations without '=' (e.g. `char dst[64];` or `char *p;`)
    m_arr = LOCAL_ARRAY_DECL_RE.match(s)
    if m_arr:
        v = m_arr.group(1)
        if v not in KEYWORDS:
            exact_defs.add(v)
            base_defs.add(v)
    if (DECL_ONLY_RE.match(s) and "=" not in s) or (
        "=" not in s and re.match(r"^\s*[A-Za-z_]\w*\s+\**\s*[A-Za-z_]\w*\s*(?:\[[^;\]]*\])?\s*;\s*$", s)
        and s.split()[0] not in {"return", "goto", "break", "continue", "delete", "throw", "case"}
    ):
        ex, bs = extract_var_refs(s.rstrip(";").strip())
        exact_defs |= ex
        base_defs |= bs

    # Address-of or buffer-write calls: foo(..., &x, ...) or memcpy(dst, ...)
    for m in re.finditer(r"&\s*([A-Za-z_]\w*(?:\s*(?:->|\.)\s*[A-Za-z_]\w*)*)", s):
        tok = re.sub(r"\s+", "", m.group(1))
        root = tok.split(".")[0].split("->")[0]
        if root not in KEYWORDS:
            exact_defs.add(tok)
            base_defs.add(root)
    m_call = re.match(r"^\s*(?:memcpy|memmove|memset|strcpy|strncpy|strcat|strncat|strlcpy|strlcat|sprintf|snprintf|read|recv)\s*\(\s*([^,)]+)", s)
    if m_call:
        ex, bs = extract_var_refs(m_call.group(1))
        exact_defs |= ex
        base_defs |= bs

    return exact_defs, base_defs


def _refs_overlap(tracked_exact: set[str], tracked_base: set[str], cand_exact: set[str], cand_base: set[str]) -> bool:
    if tracked_exact & cand_exact:
        return True
    # Plain identifier in tracked matches root of field chain in candidate, and vice-versa
    plain_tracked = {t for t in tracked_exact if "." not in t and "->" not in t}
    plain_cand = {c for c in cand_exact if "." not in c and "->" not in c}
    return bool((plain_tracked & cand_base) or (plain_cand & tracked_base))


def _ensure_slice_tables(parsed: dict) -> None:
    """Lazily precompute per-line spans, guard flags, var refs, lvalue defs, and early-exit info once per function."""
    if "refs" in parsed:
        return
    n = parsed["n"]
    clean = parsed["clean"]
    kinds = parsed["kinds"]
    depth_before = parsed["depth_before"]

    is_guard = [is_guard_code(cl) if kinds[i] is None else False for i, cl in enumerate(clean)]
    spans = [_expand_multiline_stmt(parsed, i) if kinds[i] is None else [i] for i in range(n)]
    refs = [extract_var_refs(clean[i]) if kinds[i] is None else (set(), set()) for i in range(n)]
    defs = [_extract_lvalue_defs(clean[i]) if (kinds[i] is None and not is_guard[i]) else (set(), set()) for i in range(n)]

    early_guard: list[tuple[set[str], set[str], int | None] | None] = [None] * n
    for i in range(n):
        if not is_guard[i]:
            continue
        span = spans[i]
        guard_d = depth_before[i]
        peek_lines = [clean[j] for j in span]
        for j in range(span[-1] + 1, min(n, span[-1] + 5)):
            if depth_before[j] <= guard_d and not clean[j].strip().startswith("}"):
                break
            peek_lines.append(clean[j])
        if EARLY_EXIT_RE.search(" ".join(peek_lines)):
            cond_ex, cond_bs = extract_var_refs(extract_guard_condition(" ".join(clean[j] for j in span)))
            exit_line = None
            if not EARLY_EXIT_RE.search(" ".join(clean[j] for j in span)):
                for j in range(span[-1] + 1, min(n, span[-1] + 5)):
                    if depth_before[j] <= guard_d:
                        break
                    if kinds[j] is None and EARLY_EXIT_RE.search(clean[j]):
                        exit_line = j
                        break
            early_guard[i] = (cond_ex, cond_bs, exit_line)

    parsed["is_guard"] = is_guard
    parsed["spans"] = spans
    parsed["refs"] = refs
    parsed["defs"] = defs
    parsed["early_guard"] = early_guard


def backward_slice(
    parsed: dict,
    anchor: int,
    max_hops: int = SLICE_MAX_HOPS,
    max_body_lines: int = SLICE_MAX_BODY_LINES,
) -> dict:
    """Lightweight intra-procedural backward data + control + guard slice from `anchor`.

    Returns dict with `sig_lines`, `body_lines`, `all_lines` (sorted 0-based indices),
    `n_body_lines`, `n_all_lines`, and `chars_all`.
    """
    n = parsed["n"]
    if n == 0 or anchor < 0 or anchor >= n:
        return {"sig_lines": [], "body_lines": [], "all_lines": [], "n_body_lines": 0, "n_all_lines": 0, "chars_all": 0}

    _ensure_slice_tables(parsed)
    kinds = parsed["kinds"]
    clean = parsed["clean"]
    depth_before = parsed["depth_before"]
    depth_after = parsed["depth_after"]
    is_guard = parsed["is_guard"]
    spans = parsed["spans"]
    refs = parsed["refs"]
    defs = parsed["defs"]
    early_guard = parsed["early_guard"]

    sig_end = parsed["sig_end"]
    sig_lines = [i for i in range(0, sig_end + 1) if kinds[i] is None or i == 0]
    body_picked: dict[int, int] = {}  # line_idx -> priority (0=anchor, 1=enclosing/hop1, ...)

    tracked_exact: set[str] = set()
    tracked_base: set[str] = set()
    for li in spans[anchor]:
        if li > sig_end:
            body_picked[li] = 0
            ex, bs = refs[li]
            tracked_exact |= ex
            tracked_base |= bs

    # 1. Enclosing control blocks & direct single-line `if (...)` immediately above anchor
    min_depth = depth_before[anchor]
    if anchor - 1 > sig_end and kinds[anchor - 1] is None:
        prev_cl = clean[anchor - 1].strip()
        if is_guard[anchor - 1] and not prev_cl.endswith((";", "}")):
            for li in spans[anchor - 1]:
                if li > sig_end:
                    body_picked.setdefault(li, 1)
                    ex, bs = refs[li]
                    tracked_exact |= ex
                    tracked_base |= bs

    for i in range(anchor - 1, sig_end, -1):
        db = depth_before[i]
        da = depth_after[i]
        if db < min_depth and da >= min_depth:
            hdr = i
            while hdr > sig_end + 1 and not is_guard[hdr] and clean[hdr].strip() == "{":
                hdr -= 1
            for li in spans[hdr]:
                if li > sig_end:
                    body_picked.setdefault(li, 1)
                    ex, bs = refs[li]
                    tracked_exact |= ex
                    tracked_base |= bs
            min_depth = db

    # Precompute reachable scope envelope walking backwards from anchor
    env_depth = [0] * n
    cur_min = depth_before[anchor]
    for i in range(anchor, -1, -1):
        cur_min = min(cur_min, depth_before[i])
        env_depth[i] = cur_min

    # 2. Iterative backward data-dependence + early-exit guard pass
    frontier_exact = set(tracked_exact)
    frontier_base = set(tracked_base)
    for hop in range(1, max_hops + 1):
        next_exact: set[str] = set()
        next_base: set[str] = set()
        for i in range(anchor - 1, sig_end, -1):
            if kinds[i] is not None:
                continue
            eg = early_guard[i]
            if eg is not None and depth_before[i] <= env_depth[i]:
                cond_ex, cond_bs, exit_line = eg
                if _refs_overlap(tracked_exact, tracked_base, cond_ex, cond_bs):
                    for li in spans[i]:
                        if li > sig_end:
                            body_picked.setdefault(li, hop)
                    if exit_line is not None and exit_line > sig_end:
                        body_picked.setdefault(exit_line, hop)
            # Data dependence: definitions/mutations on ancestor or same-depth lines
            if depth_before[i] <= env_depth[i] + 1:
                def_ex, def_bs = defs[i]
                if def_ex and _refs_overlap(frontier_exact, frontier_base, def_ex, def_bs):
                    span = spans[i]
                    for li in span:
                        if li > sig_end:
                            body_picked.setdefault(li, hop)
                    if depth_before[i] > env_depth[i]:
                        for g_up in range(i - 1, max(sig_end, i - 4), -1):
                            if depth_before[g_up] < depth_before[i] and is_guard[g_up]:
                                for li in spans[g_up]:
                                    if li > sig_end:
                                        body_picked.setdefault(li, hop)
                                break
                    for li in span:
                        r_ex, r_bs = refs[li]
                        next_exact |= r_ex
                        next_base |= r_bs
        tracked_exact |= next_exact
        tracked_base |= next_base
        frontier_exact = next_exact
        frontier_base = next_base
        if not frontier_exact:
            break

    # Apply budget cap by (priority, distance to anchor)
    if len(body_picked) > max_body_lines:
        kept = sorted(body_picked.items(), key=lambda kv: (kv[1], abs(anchor - kv[0]), kv[0]))[:max_body_lines]
        body_lines = sorted(k for k, _ in kept)
    else:
        body_lines = sorted(body_picked.keys())

    all_lines = sorted(set(sig_lines) | set(body_lines))
    raw = parsed["raw"]
    chars_all = sum(len(raw[i]) for i in all_lines) + max(0, len(all_lines) - 1)
    return {
        "sig_lines": sig_lines,
        "body_lines": body_lines,
        "all_lines": all_lines,
        "n_body_lines": len(body_lines),
        "n_all_lines": len(all_lines),
        "chars_all": chars_all,
    }


def _line_hunk_geometry(func_v: str, func_f: str, pv_clean: dict, pf_clean: dict) -> dict:
    """Compute exact 0-based hunk positions and patch geometry on `func_v` and `func_f`."""
    av = [x.strip() for x in func_v.split("\n")]
    bf = [x.strip() for x in func_f.split("\n")]
    opcodes = difflib.SequenceMatcher(None, av, bf, autojunk=False).get_opcodes()

    hunks_f: list[dict] = []
    hunks_v: list[dict] = []
    patch_lines_f: set[int] = set()
    patch_lines_v: set[int] = set()
    ops_seen: set[str] = set()

    for op, i1, i2, j1, j2 in opcodes:
        if op == "equal":
            continue
        v_non_triv = [i for i in range(i1, i2) if pv_clean["kinds"][i] is None]
        f_non_triv = [j for j in range(j1, j2) if pf_clean["kinds"][j] is None]
        if not v_non_triv and not f_non_triv:
            continue
        ops_seen.add(op)
        if f_non_triv:
            patch_lines_f.update(f_non_triv)
            hunks_f.append({"op": op, "start": min(f_non_triv), "end": max(f_non_triv), "lines": f_non_triv})
        else:
            # Pure deletion: anchor in `f` is nearest real code line at/around `j1`
            anc = min(max(0, j1), max(0, pf_clean["n"] - 1))
            if pf_clean["n"] > 0:
                patch_lines_f.add(anc)
            hunks_f.append({"op": op, "start": anc, "end": anc, "lines": [anc] if pf_clean["n"] > 0 else []})
        if v_non_triv:
            patch_lines_v.update(v_non_triv)
            hunks_v.append({"op": op, "start": min(v_non_triv), "end": max(v_non_triv), "lines": v_non_triv})
        else:
            anc_v = min(max(0, i1), max(0, pv_clean["n"] - 1))
            hunks_v.append({"op": op, "start": anc_v, "end": anc_v, "lines": []})

    span_f = (max(h["end"] for h in hunks_f) - min(h["start"] for h in hunks_f) + 1) if hunks_f else 0
    span_v = (max(h["end"] for h in hunks_v) - min(h["start"] for h in hunks_v) + 1) if hunks_v else 0
    gap_f = (hunks_f[-1]["start"] - hunks_f[0]["end"]) if len(hunks_f) >= 2 else 0

    # Mapping from lines in `v` to counterpart lines in `f` (for evaluating `v`-selected anchors on `f`)
    v_to_f: dict[int, int] = {}
    for op, i1, i2, j1, j2 in opcodes:
        if op == "equal":
            for off in range(i2 - i1):
                v_to_f[i1 + off] = j1 + off
        elif op in ("replace", "delete"):
            for i in range(i1, i2):
                v_to_f[i] = min(max(0, j1), max(0, pf_clean["n"] - 1))

    return {
        "opcodes": opcodes,
        "ops_seen": sorted(ops_seen),
        "n_hunks": len(hunks_f),
        "hunks_f": hunks_f,
        "hunks_v": hunks_v,
        "patch_lines_f": sorted(patch_lines_f),
        "patch_lines_v": sorted(patch_lines_v),
        "span_f": span_f,
        "span_v": span_v,
        "gap_f": gap_f,
        "v_to_f": v_to_f,
    }


def _classify_z3_guard(cond_expr: str, pf: dict, func_f: str) -> dict:
    """Assess whether an added guard condition compares a variable strictly against constants or local sizes."""
    # Find local array names & local constant-initialized scalars in `func_f`
    local_arrays: set[str] = set()
    local_const_vars: set[str] = set()
    for i in range(pf["sig_end"] + 1, pf["n"]):
        if pf["kinds"][i] is not None:
            continue
        cl = pf["clean"][i]
        m_arr = LOCAL_ARRAY_DECL_RE.match(cl)
        if m_arr and NUM_LIT_RE.match(m_arr.group(2).strip()):
            local_arrays.add(m_arr.group(1))
        m_c = LOCAL_CONST_DECL_RE.match(cl)
        if m_c:
            rhs = m_c.group(2).strip()
            if NUM_LIT_RE.match(rhs) or "sizeof" in rhs:
                local_const_vars.add(m_c.group(1))

    # Strip `sizeof(...)` tokens and examine remaining calls/fields/macros/identifiers in `cond_expr`
    cond_no_sizeof = re.sub(r"\bsizeof\s*(?:\([^)]*\)|[A-Za-z_]\w*)", " 0 ", cond_expr)
    calls = [m.group(1) for m in CALL_RE.finditer(cond_no_sizeof) if m.group(1) not in KEYWORDS]
    has_field = bool(CHAIN_RE.search(cond_no_sizeof))
    all_ids = [m.group(0) for m in IDENT_RE.finditer(cond_no_sizeof)]
    macros = [w for w in all_ids if w.isupper() and len(w) > 1 and w not in KEYWORDS and w not in STD_LIMITS]

    # Check non-keyword, non-limit, non-const variables referenced in condition
    vars_in_cond = [
        w for w in all_ids
        if w not in KEYWORDS and w not in STD_LIMITS and w not in macros and w not in calls
        and w not in local_const_vars and not w[0].isdigit()
    ]
    # Pure constant / NULL / sizeof / local-const comparison:
    # must have >=1 variable, no external call inside condition, no struct field chain, no unknown project macro,
    # and if comparing two distinct unknown variables (e.g., `len > max_len` where `max_len` is a param), exclude unless <=1 distinct var
    distinct_unknown_vars = set(vars_in_cond)
    # Detect comparisons like `a < b` where two different unknown variables are compared
    compares_two_unknown_vars = len(distinct_unknown_vars) >= 2 and bool(re.search(r"(?:<=?|>=?|==|!=)", cond_no_sizeof))

    reasons: list[str] = []
    if calls:
        reasons.append("uses_callee")
    if has_field:
        reasons.append("uses_field")
    if macros:
        reasons.append("uses_macro")
    if compares_two_unknown_vars:
        reasons.append("compares_two_vars")
    if not distinct_unknown_vars and not calls and not has_field:
        reasons.append("no_var")

    guard_local = (len(reasons) == 0)
    # Stricter end-to-end intra-procedural check: null/zero check, or local array size / sizeof / local const visible in function
    is_null_or_neg = bool(re.search(r"(?:\bNULL\b|\bnullptr\b|==\s*0\b|!=\s*0\b|<\s*0\b|<=\s*0\b|^\s*!)", cond_expr))
    uses_sizeof_or_local_arr = ("sizeof" in cond_expr) or bool(local_arrays) or bool(local_const_vars & set(all_ids))
    both_sides_local = guard_local and (is_null_or_neg or uses_sizeof_or_local_arr)
    return {
        "guard_local": guard_local,
        "both_sides_local": both_sides_local,
        "reasons": reasons,
        "local_arrays": sorted(local_arrays),
    }


def _extract_added_guards(pv: dict, pf: dict, geom: dict) -> list[dict]:
    """Identify newly inserted/modified guard lines in `func_f` and their tested variables."""
    deleted_clean_set = {pv["clean"][i].strip() for i in geom["patch_lines_v"] if i < pv["n"]}
    out: list[dict] = []
    patch_set = set(geom["patch_lines_f"])
    for h in geom["hunks_f"]:
        if h["op"] == "delete":
            continue
        for j in h["lines"]:
            cl = pf["clean"][j]
            if not is_guard_code(cl) or cl.strip() in deleted_clean_set:
                continue
            cond = extract_guard_condition(cl)
            ex, bs = extract_var_refs(cond)
            if not ex:
                # Handle multi-line `if (a < 0 ||\n b > 10)`
                span = _expand_multiline_stmt(pf, j)
                full_cl = " ".join(pf["clean"][k] for k in span)
                cond = extract_guard_condition(full_cl)
                ex, bs = extract_var_refs(cond)
            if not ex:
                continue
            # First downstream real code statement after guard (not inside same added guard hunk if early-exit)
            downstream_use = None
            upstream_use = None
            for u in range(j + 1, pf["n"]):
                if pf["kinds"][u] is not None:
                    continue
                if u in patch_set and EARLY_EXIT_RE.search(pf["clean"][u]):
                    continue
                u_ex, u_bs = extract_var_refs(pf["clean"][u])
                if _refs_overlap(ex, bs, u_ex, u_bs):
                    downstream_use = u
                    break
            for u in range(j - 1, -1, -1):
                if pf["kinds"][u] is not None:
                    continue
                if u in patch_set:
                    continue
                u_ex, u_bs = extract_var_refs(pf["clean"][u])
                if _refs_overlap(ex, bs, u_ex, u_bs):
                    upstream_use = u
                    break
            z3_info = _classify_z3_guard(cond, pf, "\n".join(pf["raw"]))
            out.append({
                "guard_line": j,
                "cond": cond,
                "vars_exact": sorted(ex),
                "vars_base": sorted(bs),
                "downstream_use": downstream_use,
                "upstream_use": upstream_use,
                "dist": (downstream_use - j) if downstream_use is not None else None,
                "z3": z3_info,
            })
    return out


def analyze_pair(func_v: str, func_f: str, meta: dict | None = None) -> dict:
    """Compute all D0 measurements for a single `(vulnerable, fixed)` function pair."""
    pv = parse_func_lines(func_v)
    pf = parse_func_lines(func_f)
    tax = taxonomy_classify(func_v, func_f)
    geom = _line_hunk_geometry(func_v, func_f, pv, pf)

    # Disjoint 5-way patch kind: trivial, add_only, del_only, modify_replace_only, mixed
    kind = tax["kind"]
    if kind == "trivial":
        kind_5 = "trivial"
    elif kind == "add_only":
        kind_5 = "add_only"
    elif kind == "del_only":
        kind_5 = "del_only"
    elif set(geom["ops_seen"]) == {"replace"}:
        kind_5 = "modify_replace_only"
    else:
        kind_5 = "mixed"

    guards = _extract_added_guards(pv, pf, geom) if kind != "trivial" else []
    adds_guard = len(guards) > 0
    # Pick primary guard (prefer one with downstream use; otherwise first added guard)
    primary_guard = next((g for g in guards if g["downstream_use"] is not None), guards[0] if guards else None)

    # Window vs backward slice on primary added guard's downstream use
    guard_win_keep = {}
    guard_slice_keep = None
    guard_slice_stats = None
    if primary_guard is not None and primary_guard["downstream_use"] is not None:
        u = primary_guard["downstream_use"]
        g_line = primary_guard["guard_line"]
        dist = u - g_line
        for w in WINDOWS:
            guard_win_keep[w] = (dist <= w // 2)
        sl_u = backward_slice(pf, u)
        guard_slice_keep = (g_line in sl_u["all_lines"])
        guard_slice_stats = {"n_body": sl_u["n_body_lines"], "n_all": sl_u["n_all_lines"], "chars": sl_u["chars_all"]}

    # Backward slice coverage from syntactic AST sinks on `func_f` (or `func_v` for del_only)
    sinks_f = extract_ast_sinks(pf)
    sinks_v = extract_ast_sinks(pv)
    patch_set_f = set(geom["patch_lines_f"])
    patch_set_v = set(geom["patch_lines_v"])

    sink_slices_f = {s: backward_slice(pf, s) for s in sinks_f}
    slice_hits_any_f = any(bool(set(sl["all_lines"]) & patch_set_f) for sl in sink_slices_f.values())
    slice_hits_all_f = any(patch_set_f.issubset(set(sl["all_lines"])) for sl in sink_slices_f.values()) if patch_set_f else False

    # Also check union with del_only on `v` when `f` removed the sink itself (lazy on `v` otherwise)
    sink_slices_v = {s: backward_slice(pv, s) for s in sinks_v} if kind == "del_only" else {}
    slice_hits_any_v = any(bool(set(sl["all_lines"]) & patch_set_v) for sl in sink_slices_v.values()) if (kind == "del_only" and patch_set_v) else False
    slice_covers_patch = (slice_hits_any_f or (kind == "del_only" and slice_hits_any_v)) if kind != "trivial" else False
    slice_covers_all_hunks = (
        slice_hits_all_f or (kind == "del_only" and any(patch_set_v.issubset(set(sl["all_lines"])) for sl in sink_slices_v.values()))
    ) if kind != "trivial" else False

    # Length comparison between matched slice in `v` and `f` around the same syntactic sink
    # Prefer a sink whose slice hits the patch in `f` and whose line maps back to a sink in `v`
    matched_slice_len = None
    f_to_v = {v: k for k, v in geom["v_to_f"].items() if k not in patch_set_v}
    cand_sinks_f = [s for s, sl in sink_slices_f.items() if set(sl["all_lines"]) & patch_set_f] or sinks_f
    for s_f in cand_sinks_f:
        if s_f in f_to_v:
            s_v = f_to_v[s_f]
            sl_f = sink_slices_f[s_f]
            sl_v = sink_slices_v.get(s_v) or backward_slice(pv, s_v)
            matched_slice_len = {
                "lines_v": sl_v["n_all_lines"],
                "lines_f": sl_f["n_all_lines"],
                "body_v": sl_v["n_body_lines"],
                "body_f": sl_f["n_body_lines"],
                "chars_v": sl_v["chars_all"],
                "chars_f": sl_f["chars_all"],
                "f_longer_chars": sl_f["chars_all"] > sl_v["chars_all"],
                "f_longer_lines": sl_f["n_all_lines"] > sl_v["n_all_lines"],
            }
            break

    # Z3 feasibility across added guards (true if at least one added guard qualifies)
    z3_guard_local = any(g["z3"]["guard_local"] for g in guards)
    z3_both_local = any(g["z3"]["both_sides_local"] for g in guards)
    z3_reasons = sorted({r for g in guards for r in g["z3"]["reasons"]})

    # Target lines on `func_v` for anchor evaluation (strictly binary: 357 changed vs 207 add_only on test)
    raw_flaw_v = diff_flaw_lines(func_v, func_f)
    if raw_flaw_v:
        anchor_group = "changed"
        target_lines_v = raw_flaw_v
    else:
        anchor_group = "add_only"
        target_lines_v = diff_flaw_lines_anchored(func_v, func_f, mode="both")

    out = {
        "kind": kind,
        "kind_5": kind_5,
        "anchor_group": anchor_group,
        "n_lines_v": pv["n"],
        "n_lines_f": pf["n"],
        "n_hunks": geom["n_hunks"],
        "span_f": geom["span_f"],
        "span_v": geom["span_v"],
        "gap_f": geom["gap_f"],
        "patch_lines_f": geom["patch_lines_f"],
        "patch_lines_v": geom["patch_lines_v"],
        "target_lines_v": target_lines_v,
        "v_to_f": geom["v_to_f"],
        "adds_guard": adds_guard,
        "n_guards_added": len(guards),
        "primary_guard": primary_guard,
        "guard_win_keep": guard_win_keep,
        "guard_slice_keep": guard_slice_keep,
        "guard_slice_stats": guard_slice_stats,
        "window_hunk_local": {w: (kind != "trivial" and geom["n_hunks"] > 0 and geom["span_f"] <= w) for w in WINDOWS},
        "sinks_v": sinks_v,
        "sinks_f": sinks_f,
        "slice_covers_patch": slice_covers_patch,
        "slice_covers_all_hunks": slice_covers_all_hunks,
        "matched_slice_len": matched_slice_len,
        "z3_guard_local": z3_guard_local,
        "z3_both_local": z3_both_local,
        "z3_reasons": z3_reasons,
        "a_to_b": tax["a_to_b"],
        "outside": tax["outside"],
    }
    if meta:
        out.update(meta)
    return out


def _quantile(vals: list[float], q: float) -> float | None:
    if not vals:
        return None
    sv = sorted(vals)
    pos = min(len(sv) - 1, max(0, int(round(q * (len(sv) - 1)))))
    return round(float(sv[pos]), 2)


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 1) if den else 0.0


def summarise_split(records: list[dict]) -> dict:
    """Aggregate Measurements 1..4 over a list of `analyze_pair` outputs."""
    n = len(records)
    kind_c = Counter(r["kind"] for r in records)
    kind5_c = Counter(r["kind_5"] for r in records)
    hunk_buckets = Counter(
        "0" if r["n_hunks"] == 0 else ("1" if r["n_hunks"] == 1 else ("2" if r["n_hunks"] == 2 else "3+"))
        for r in records
    )
    non_triv = [r for r in records if r["kind"] != "trivial"]
    spans = [r["span_f"] for r in non_triv if r["span_f"] > 0]
    gaps = [r["gap_f"] for r in non_triv if r["n_hunks"] >= 2]

    guards_rec = [r for r in records if r["adds_guard"]]
    down_rec = [r for r in guards_rec if r["primary_guard"] and r["primary_guard"]["downstream_use"] is not None]
    up_only = [
        r for r in guards_rec
        if r["primary_guard"] and r["primary_guard"]["downstream_use"] is None and r["primary_guard"]["upstream_use"] is not None
    ]
    dists = [r["primary_guard"]["dist"] for r in down_rec]

    win_local = {
        str(w): {"n": sum(r["window_hunk_local"][w] for r in records), "pct": _pct(sum(r["window_hunk_local"][w] for r in records), n)}
        for w in WINDOWS
    }
    win_keep_guard = {
        str(w): {
            "n": sum(bool(r["guard_win_keep"].get(w)) for r in down_rec),
            "den": len(down_rec),
            "pct": _pct(sum(bool(r["guard_win_keep"].get(w)) for r in down_rec), len(down_rec)),
        }
        for w in WINDOWS
    }
    sl_keep_n = sum(bool(r["guard_slice_keep"]) for r in down_rec)
    sl_keep_guard = {"n": sl_keep_n, "den": len(down_rec), "pct": _pct(sl_keep_n, len(down_rec))}

    sl_cov_n = sum(r["slice_covers_patch"] for r in records)
    sl_cov_all_n = sum(r["slice_covers_all_hunks"] for r in records)
    sl_cov_changed_n = sum(r["slice_covers_patch"] for r in records if r["anchor_group"] == "changed")
    sl_cov_add_n = sum(r["slice_covers_patch"] for r in records if r["anchor_group"] == "add_only")
    n_changed = sum(1 for r in records if r["anchor_group"] == "changed")
    n_add_only = sum(1 for r in records if r["anchor_group"] == "add_only")

    matched_lens = [r["matched_slice_len"] for r in records if r["matched_slice_len"] is not None]
    n_sinks_v = [len(r["sinks_v"]) for r in records]
    n_sinks_f = [len(r["sinks_f"]) for r in records]
    n_guard_sl_lines = [r["guard_slice_stats"]["n_all"] for r in down_rec if r["guard_slice_stats"]]

    z3_gl = sum(r["z3_guard_local"] for r in records)
    z3_bl = sum(r["z3_both_local"] for r in records)
    z3_reason_c = Counter(rs for r in guards_rec for rs in r["z3_reasons"])

    return {
        "pairs": n,
        "non_trivial": len(non_triv),
        "anchor_groups": {"changed": n_changed, "add_only": n_add_only},
        "kind": {k: {"n": kind_c[k], "pct": _pct(kind_c[k], n)} for k in ("add_only", "modify", "del_only", "trivial")},
        "kind_5": {k: {"n": kind5_c[k], "pct": _pct(kind5_c[k], n)} for k in ("add_only", "modify_replace_only", "mixed", "del_only", "trivial")},
        "hunks": {k: {"n": hunk_buckets[k], "pct": _pct(hunk_buckets[k], n)} for k in ("1", "2", "3+", "0")},
        "span_f": {"median": _quantile(spans, 0.5), "p75": _quantile(spans, 0.75), "p90": _quantile(spans, 0.9), "max": max(spans) if spans else None},
        "gap_multi_hunk": {"n": len(gaps), "median": _quantile(gaps, 0.5), "p75": _quantile(gaps, 0.75), "p90": _quantile(gaps, 0.9)},
        "adds_guard": {"n": len(guards_rec), "pct_of_all": _pct(len(guards_rec), n)},
        "guard_use": {
            "downstream_found": {"n": len(down_rec), "pct_of_guards": _pct(len(down_rec), len(guards_rec)), "pct_of_all": _pct(len(down_rec), n)},
            "upstream_only": {"n": len(up_only), "pct_of_guards": _pct(len(up_only), len(guards_rec))},
            "dist_lines": {"p25": _quantile(dists, 0.25), "median": _quantile(dists, 0.5), "p75": _quantile(dists, 0.75), "p90": _quantile(dists, 0.9), "max": max(dists) if dists else None},
        },
        "window_hunk_local": win_local,
        "window_keeps_guard": win_keep_guard,
        "slice_keeps_guard": sl_keep_guard,
        "slice_covers_patch": {
            "any_hunk": {"n": sl_cov_n, "pct": _pct(sl_cov_n, n)},
            "all_hunks": {"n": sl_cov_all_n, "pct": _pct(sl_cov_all_n, n)},
            "changed": {"n": sl_cov_changed_n, "den": n_changed, "pct": _pct(sl_cov_changed_n, n_changed)},
            "add_only": {"n": sl_cov_add_n, "den": n_add_only, "pct": _pct(sl_cov_add_n, n_add_only)},
        },
        "slice_length": {
            "matched_n": len(matched_lens),
            "median_lines_v": _quantile([m["lines_v"] for m in matched_lens], 0.5),
            "median_lines_f": _quantile([m["lines_f"] for m in matched_lens], 0.5),
            "median_body_v": _quantile([m["body_v"] for m in matched_lens], 0.5),
            "median_body_f": _quantile([m["body_f"] for m in matched_lens], 0.5),
            "median_chars_v": _quantile([m["chars_v"] for m in matched_lens], 0.5),
            "median_chars_f": _quantile([m["chars_f"] for m in matched_lens], 0.5),
            "f_longer_chars_pct": _pct(sum(m["f_longer_chars"] for m in matched_lens), len(matched_lens)),
            "f_longer_lines_pct": _pct(sum(m["f_longer_lines"] for m in matched_lens), len(matched_lens)),
            "guard_slice_median_lines": _quantile(n_guard_sl_lines, 0.5),
            "empty_slice_pct": _pct(sum(1 for m in matched_lens if m["body_f"] == 0), len(matched_lens)),
        },
        "ast_sinks_per_func": {
            "v_mean": round(statistics.fmean(n_sinks_v), 2) if n_sinks_v else 0.0,
            "v_median": _quantile(n_sinks_v, 0.5),
            "v_p75": _quantile(n_sinks_v, 0.75),
            "v_p90": _quantile(n_sinks_v, 0.9),
            "v_zero_pct": _pct(sum(x == 0 for x in n_sinks_v), n),
            "f_median": _quantile(n_sinks_f, 0.5),
        },
        "z3": {
            "guard_local": {"n": z3_gl, "pct_of_all": _pct(z3_gl, n), "pct_of_guards": _pct(z3_gl, len(guards_rec))},
            "both_sides_local": {"n": z3_bl, "pct_of_all": _pct(z3_bl, n), "pct_of_guards": _pct(z3_bl, len(guards_rec))},
            "fail_reasons_in_guards": dict(z3_reason_c.most_common()),
        },
    }


def select_unit_and_window(train_sum: dict, valid_sum: dict) -> dict:
    """Pre-registered selection strictly on train + valid (never on test)."""
    # Pick smallest W in WINDOWS where both train & valid window_hunk_local >= 75%, else 21
    chosen_w = 21
    for w in WINDOWS:
        if train_sum["window_hunk_local"][str(w)]["pct"] >= 75.0 and valid_sum["window_hunk_local"][str(w)]["pct"] >= 75.0:
            chosen_w = w
            break

    v_slice_guard = valid_sum["slice_keeps_guard"]["pct"]
    v_win_guard = valid_sum["window_keeps_guard"][str(chosen_w)]["pct"]
    t_slice_guard = train_sum["slice_keeps_guard"]["pct"]
    t_win_guard = train_sum["window_keeps_guard"][str(chosen_w)]["pct"]
    v_slice_cov = valid_sum["slice_covers_patch"]["any_hunk"]["pct"]
    t_slice_cov = train_sum["slice_covers_patch"]["any_hunk"]["pct"]

    if v_slice_guard > v_win_guard and t_slice_guard > t_win_guard and v_slice_cov >= 50.0:
        chosen_unit = "backward_slice"
        rule = (
            f"backward_slice beats window W={chosen_w} on guard retention "
            f"(valid {v_slice_guard}% vs {v_win_guard}%, train {t_slice_guard}% vs {t_win_guard}%) "
            f"and covers {v_slice_cov}% (>=50%) valid pairs via AST-sink slices."
        )
        local_def = "non_trivial AND slice_covers_patch (at least one syntactic sink's backward slice covers >=1 patched line)"
    else:
        chosen_unit = f"window_{chosen_w}"
        rule = f"window W={chosen_w} chosen (valid guard retention {v_win_guard}% vs slice {v_slice_guard}%, slice cov {v_slice_cov}%)."
        local_def = f"non_trivial AND all patch hunks span <= {chosen_w} lines"

    return {
        "chosen_w": chosen_w,
        "chosen_unit": chosen_unit,
        "local_pair_definition": local_def,
        "selection_rule": rule,
        "valid_slice_keeps_guard_pct": v_slice_guard,
        "valid_window_keeps_guard_pct": v_win_guard,
        "valid_slice_covers_patch_pct": v_slice_cov,
        "train_slice_covers_patch_pct": t_slice_cov,
    }


def _rank_anchors_for_func(func: str, method: str, line_scores: list[float] | None, sinks: list[int], seed: int = 0) -> list[int]:
    """Order line indices on `func` using NMS r=3 (`diverse_topk_order`) consistently across models and controls."""
    n = func.count("\n") + 1
    if method == "model":
        assert line_scores is not None
        return diverse_topk_order(func, line_scores, radius=3, mask_trivial=True)
    if method == "longest":
        sc = baseline_line_scores(func, "longest")
        return diverse_topk_order(func, sc, radius=3, mask_trivial=True)
    if method == "random":
        sc = baseline_line_scores(func, "random", seed=seed)
        return diverse_topk_order(func, sc, radius=3, mask_trivial=True)
    if method == "ast_sinks_doc":
        # Syntactic sinks in source order, passed through same NMS r=3
        sc = [-1e9] * n
        for rank, idx in enumerate(sinks):
            if 0 <= idx < n:
                sc[idx] = float(len(sinks) - rank)
        return diverse_topk_order(func, sc, radius=3, mask_trivial=True)
    if method == "ast_sinks_5a":
        assert line_scores is not None
        sink_set = set(sinks)
        sc = [line_scores[i] if (i in sink_set and i < len(line_scores)) else (-1e9 + (line_scores[i] if i < len(line_scores) else 0.0) * 1e-4) for i in range(n)]
        return diverse_topk_order(func, sc, radius=3, mask_trivial=True)
    raise ValueError(f"Unknown anchor method: {method}")


def eval_anchors(
    pairs_raw: list[tuple[str, str]],
    analyzed: list[dict],
    chosen_w: int,
    scores_v_list: dict[str, list[list[float]]] | None = None,
    scores_f_list: dict[str, list[list[float]]] | None = None,
) -> dict:
    """Evaluate anchor sources across Top-K (all passed through NMS r=3) split by changed vs add_only."""
    half_w = chosen_w // 2
    scores_v_list = scores_v_list or {}
    scores_f_list = scores_f_list or {}

    methods: list[tuple[str, str, str | None]] = [
        ("longest_nms_r3", "longest", None),
        ("random_nms_r3_20seeds", "random", None),
        ("ast_sinks_all", "ast_sinks_doc", None),
    ]
    for model_name in sorted(scores_v_list.keys()):
        methods.append((f"{model_name}_nms_r3", "model", model_name))
        methods.append((f"{model_name}_ast_sinks_nms_r3", "ast_sinks_5a", model_name))

    # Precompute backward slices for `func_f` lazily per pair and memoize slice hits per `(idx_p, line_idx)`
    pf_cache = [parse_func_lines(ff) for _, ff in pairs_raw]
    slice_hit_cache: dict[tuple[int, int], bool] = {}

    def _slice_hits(idx_p: int, line_f: int, patch_f: set[int]) -> bool:
        key = (idx_p, line_f)
        if key not in slice_hit_cache:
            slice_hit_cache[key] = bool(set(backward_slice(pf_cache[idx_p], line_f)["all_lines"]) & patch_f)
        return slice_hit_cache[key]

    out: dict = {}
    for label, kind, mkey in methods:
        n_seeds = 20 if kind == "random" else 1
        by_group = {"all": [], "changed": [], "add_only": []}
        for idx_p, ((fv, ff), rec) in enumerate(zip(pairs_raw, analyzed)):
            grp = rec["anchor_group"]
            targets_v = rec["target_lines_v"]
            patch_f = set(rec["patch_lines_f"])
            v_to_f = rec["v_to_f"]
            sc_v = scores_v_list[mkey][idx_p] if mkey and mkey in scores_v_list else None
            sc_f = scores_f_list[mkey][idx_p] if mkey and mkey in scores_f_list else None

            seed_res_h2 = {k: 0.0 for k in ANCHOR_KS}
            seed_res_w = {k: 0.0 for k in ANCHOR_KS}
            seed_res_sl_v = {k: 0.0 for k in ANCHOR_KS}
            seed_res_sl_f = {k: 0.0 for k in ANCHOR_KS}

            for sd in range(n_seeds):
                order_v = _rank_anchors_for_func(fv, kind, sc_v, rec["sinks_v"], seed=idx_p * 100 + sd)
                order_f = _rank_anchors_for_func(ff, kind, sc_f, rec["sinks_f"], seed=idx_p * 100 + sd + 1)
                _, r_h2 = first_hit_ranks(order_v, targets_v, tol=2)
                _, r_w = first_hit_ranks(order_v, targets_v, tol=half_w)
                for k in ANCHOR_KS:
                    if r_h2 < k:
                        seed_res_h2[k] += 1.0 / n_seeds
                    if r_w < k:
                        seed_res_w[k] += 1.0 / n_seeds
                    # Slice hit on f via anchors picked on v (mapped to f) and directly on f
                    sl_hit_v = False
                    for av in order_v[:k]:
                        af = v_to_f.get(av)
                        if af is not None and _slice_hits(idx_p, af, patch_f):
                            sl_hit_v = True
                            break
                    if sl_hit_v:
                        seed_res_sl_v[k] += 1.0 / n_seeds
                    sl_hit_f = False
                    for af in order_f[:k]:
                        if _slice_hits(idx_p, af, patch_f):
                            sl_hit_f = True
                            break
                    if sl_hit_f:
                        seed_res_sl_f[k] += 1.0 / n_seeds

            item = {"h2": seed_res_h2, "w": seed_res_w, "sl_v": seed_res_sl_v, "sl_f": seed_res_sl_f}
            by_group["all"].append(item)
            if grp in ("changed", "add_only"):
                by_group[grp].append(item)

        # Also evaluate ALL syntactic AST sinks without K cap
        all_sinks_sl = None
        if kind == "ast_sinks_doc":
            all_sinks_sl = {}
            for gname in ("all", "changed", "add_only"):
                sub = [
                    rec for rec in analyzed
                    if gname == "all" or rec["anchor_group"] == gname
                ]
                hits_sl = sum(rec["slice_covers_patch"] for rec in sub)
                hits_h2 = sum(
                    1 for rec in sub
                    if any(abs(s - t) <= 2 for s in rec["sinks_v"] for t in rec["target_lines_v"])
                )
                all_sinks_sl[gname] = {
                    "n": len(sub),
                    "hunk2_pct": _pct(hits_h2, len(sub)),
                    "slice_covers_patch_pct": _pct(hits_sl, len(sub)),
                }

        res_m = {}
        for gname, items in by_group.items():
            den = len(items)
            res_m[gname] = {
                "n": den,
                "hunk2": {str(k): round(100.0 * sum(x["h2"][k] for x in items) / max(den, 1), 1) for k in ANCHOR_KS},
                f"win_{chosen_w}": {str(k): round(100.0 * sum(x["w"][k] for x in items) / max(den, 1), 1) for k in ANCHOR_KS},
                "slice_hit_from_v": {str(k): round(100.0 * sum(x["sl_v"][k] for x in items) / max(den, 1), 1) for k in ANCHOR_KS},
                "slice_hit_from_f": {str(k): round(100.0 * sum(x["sl_f"][k] for x in items) / max(den, 1), 1) for k in ANCHOR_KS},
            }
        if all_sinks_sl is not None:
            res_m["uncapped_all_sinks"] = all_sinks_sl
        out[label] = res_m
    return out


def load_primevul_pairs(primevul_dir: Path, split: str) -> list[dict]:
    """Load consecutive `(vulnerable, fixed)` pairs from `primevul_<split>_paired.jsonl`."""
    rows = load_jsonl(primevul_dir / f"primevul_{split}_paired.jsonl")
    pairs = []
    for k in range(0, len(rows) - 1, 2):
        v, f = rows[k], rows[k + 1]
        if v["commit_id"] != f["commit_id"] or {v["target"], f["target"]} != {0, 1}:
            continue
        if v["target"] == 0:
            v, f = f, v
        pairs.append({
            "pair_k": k // 2,
            "idx_v": v["idx"],
            "idx_f": f["idx"],
            "commit_id": v["commit_id"],
            "project": v.get("project", ""),
            "cwe": v.get("cwe", []),
            "func_v": v["func"],
            "func_f": f["func"],
        })
    return pairs


def align_pair_line_scores(pairs: list[dict], score_path: Path, name: str, log) -> tuple[list[list[float]], list[list[float]]]:
    """Safely align paired `primevul_pair_lines.jsonl` (handling duplicate `idx` and `v0/f0` numbering)."""
    rows = load_jsonl(score_path)
    queue_by_content: dict[tuple[str, str], list[tuple[list[float], list[float]]]] = defaultdict(list)
    ordered_pairs: list[tuple[str, str, list[float], list[float]]] = []
    for k in range(0, len(rows) - 1, 2):
        a, b = rows[k], rows[k + 1]
        if a["target"] == 0:
            a, b = b, a
        ordered_pairs.append((a["func"], b["func"], a["line_scores"], b["line_scores"]))
        queue_by_content[(a["func"], b["func"])].append((a["line_scores"], b["line_scores"]))

    sc_v_all: list[list[float]] = []
    sc_f_all: list[list[float]] = []
    exact_order_hits = 0
    matched = 0
    for i, p in enumerate(pairs):
        fv, ff = p["func_v"], p["func_f"]
        if i < len(ordered_pairs) and ordered_pairs[i][0] == fv and ordered_pairs[i][1] == ff:
            exact_order_hits += 1
        q = queue_by_content.get((fv, ff))
        if not q:
            raise AssertionError(f"{name}: missing pair {i} (idx_v={p['idx_v']}) in {score_path}")
        sv, sf = q.pop(0)
        if len(sv) != fv.count("\n") + 1 or len(sf) != ff.count("\n") + 1:
            raise AssertionError(f"{name}: line_scores length mismatch on pair {i} (idx_v={p['idx_v']})")
        sc_v_all.append(sv)
        sc_f_all.append(sf)
        matched += 1
    log(f"[align] {name}: matched {matched}/{len(pairs)} pairs (exact row-order matches: {exact_order_hits}/{len(pairs)}) from {score_path}")
    return sc_v_all, sc_f_all


def align_post148_scores(pairs148: list[dict], score_path: Path, log) -> tuple[list[list[float]], list[list[float]]]:
    rows = load_jsonl(score_path)
    by_id = {r["idx"]: r for r in rows}
    sc_v_all, sc_f_all = [], []
    for p in pairs148:
        pid = p["pair_id"]
        rv = by_id.get(f"{pid}:v")
        rf = by_id.get(f"{pid}:f")
        if rv is None or rf is None:
            raise AssertionError(f"post148 scores missing {pid} in {score_path}")
        if len(rv["line_scores"]) != p["func_v"].count("\n") + 1 or len(rf["line_scores"]) != p["func_f"].count("\n") + 1:
            raise AssertionError(f"post148 line count mismatch on {pid}")
        sc_v_all.append(rv["line_scores"])
        sc_f_all.append(rf["line_scores"])
    log(f"[align] b1_modernbert_pv1 (post148): matched {len(sc_v_all)}/{len(pairs148)} pairs from {score_path}")
    return sc_v_all, sc_f_all


def format_examples(pairs: list[dict], analyzed: list[dict], chosen_w: int, seed: int = 0, k_per_cat: int = 5) -> str:
    """Write human-readable diff + extracted backward slice examples for manual inspection."""
    rng = random.Random(seed)
    pf_cache = [parse_func_lines(p["func_f"]) for p in pairs]

    def show_slice(p: dict, rec: dict, anchor: int) -> str:
        pf = pf_cache[rec["pair_k"]]
        sl = backward_slice(pf, anchor)
        patch_set = set(rec["patch_lines_f"])
        out_l = []
        for i in sl["all_lines"]:
            tag = "+" if i in patch_set else ("*" if i == anchor else " ")
            out_l.append(f"{tag} {i:3d} | {pf['raw'][i]}")
        return "\n".join(out_l)

    cats = [
        ("A. Cửa sổ hụt phép kiểm nhưng lát cắt ngược giữ được",
         lambda r: r["adds_guard"] and r["primary_guard"]["downstream_use"] is not None
         and not r["guard_win_keep"].get(chosen_w) and bool(r["guard_slice_keep"])),
        ("B. Cả cửa sổ lẫn lát cắt ngược đều hụt phép kiểm",
         lambda r: r["adds_guard"] and r["primary_guard"]["downstream_use"] is not None
         and not r["guard_win_keep"].get(chosen_w) and not r["guard_slice_keep"]),
        ("C. Cặp hợp Z3 nội hàm hoàn toàn (both_sides_local)",
         lambda r: r["z3_both_local"]),
        ("D. Bản vá chỉ thêm dòng (add_only): lát cắt từ sink AST",
         lambda r: r["anchor_group"] == "add_only" and bool(r["sinks_f"])),
    ]
    lines = [
        f"# Ví dụ kiểm tra thủ công D0 (PrimeVul test, seed {seed}, W={chosen_w})",
        "",
        "Ký hiệu trong lát cắt trên `func_f`: `+` = dòng thuộc chỗ sửa, `*` = dòng neo xuất phát, ` ` = dòng phụ thuộc dữ liệu/điều khiển hoặc chữ ký hàm.",
        "",
    ]
    for title, pred in cats:
        pool = [(p, r) for p, r in zip(pairs, analyzed) if pred(r)]
        lines.append(f"## {title} (tổng {len(pool)} cặp)")
        lines.append("")
        picked = rng.sample(pool, min(k_per_cat, len(pool))) if pool else []
        if not picked:
            lines.append("_Không có cặp nào._\n")
            continue
        for p, r in picked:
            diff = "\n".join(difflib.unified_diff(p["func_v"].split("\n"), p["func_f"].split("\n"), lineterm="", n=2))
            anchor = (r["primary_guard"]["downstream_use"]
                      if r["primary_guard"] and r["primary_guard"]["downstream_use"] is not None
                      else (r["sinks_f"][0] if r["sinks_f"] else 0))
            lines.append(
                f"### idx_v={p['idx_v']} ({p['project']}) | kind={r['kind_5']} | hunks={r['n_hunks']} | "
                f"span={r['span_f']} | guard_dist={r['primary_guard']['dist'] if r['primary_guard'] else None} | "
                f"slice_covers_patch={r['slice_covers_patch']}"
            )
            lines.append("")
            lines.append("```diff")
            lines.append(diff[:1800])
            lines.append("```")
            lines.append("")
            lines.append(f"Lát cắt ngược trên `func_f` từ dòng `{anchor}`:")
            lines.append("")
            lines.append("```c")
            lines.append(show_slice(p, r, anchor)[:1800])
            lines.append("```")
            lines.append("")
    return "\n".join(lines) + "\n"


def format_report(summary: dict) -> str:
    """Render concise Vietnamese markdown report `d0_report.md` from `d0_summary.json`."""
    sel = summary["selection"]
    tr = summary["splits"]["train"]
    va = summary["splits"]["valid"]
    te = summary["splits"]["test"]
    p148 = summary["splits"]["post148"]
    stop = summary["stopping_rule"]
    w = sel["chosen_w"]

    out = [
        "# Báo cáo bước D0 – Đo độ phủ cho hướng \"phán tại chỗ\" (0 CU)",
        "",
        f"- **Thời gian chạy:** {summary['timestamp']}",
        f"- **Chọn trên `train` + `valid` (không nhìn `test`):** đơn vị = **`{sel['chosen_unit']}`**, cửa sổ tham chiếu **`W = {w}`**. Lý do: {sel['selection_rule']}",
        f"- **Định nghĩa \"cặp cục bộ\" đã chốt:** `{sel['local_pair_definition']}`",
        f"- **Kiểm luật dừng trên 564 cặp test:** cặp cục bộ = **{stop['local_pairs']}/{stop['total_pairs']} ({stop['local_pct']}%)**, ngưỡng dừng `< 33,3%` (`< 188/564`) → **{'KÍCH HOẠT LUẬT DỪNG' if stop['triggered'] else 'KHÔNG KÍCH HOẠT'}**.",
        "",
        "## 1. Phân loại bản vá, số hunk, khoảng cách guard → use và Z3",
        "",
        "| Chỉ số | train | valid | test | 148 cặp mới |",
        "|---|---:|---:|---:|---:|",
    ]
    cols = (tr, va, te, p148)
    row = lambda label, fn: "| " + label + " | " + " | ".join(fn(c) for c in cols) + " |"
    out.append(row("Số cặp", lambda c: f"{c['pairs']}"))
    for k, nm in (("add_only", "Chỉ thêm dòng (`add_only`)"), ("modify_replace_only", "Chỉ thay dòng (`modify_replace_only`)"),
                  ("mixed", "Hỗn hợp (`mixed`)"), ("del_only", "Chỉ xoá dòng (`del_only`)"), ("trivial", "Tầm thường (`trivial`)")):
        out.append(row(nm, lambda c, k=k: f"{c['kind_5'][k]['n']} ({c['kind_5'][k]['pct']}%)"))
    for hk in ("1", "2", "3+"):
        out.append(row(f"Số hunk = {hk}", lambda c, hk=hk: f"{c['hunks'][hk]['n']} ({c['hunks'][hk]['pct']}%)"))
    out.append(row("Span chỗ sửa: trung vị / p75 / p90 (dòng)", lambda c: f"{c['span_f']['median']} / {c['span_f']['p75']} / {c['span_f']['p90']}"))
    out.append(row("Có thêm phép kiểm (`adds_guard`)", lambda c: f"{c['adds_guard']['n']} ({c['adds_guard']['pct_of_all']}%)"))
    out.append(row("Có câu lệnh dùng biến sau phép kiểm", lambda c: f"{c['guard_use']['downstream_found']['n']} ({c['guard_use']['downstream_found']['pct_of_all']}%)"))
    out.append(row("Khoảng cách guard→use: trung vị / p75 / p90", lambda c: f"{c['guard_use']['dist_lines']['median']} / {c['guard_use']['dist_lines']['p75']} / {c['guard_use']['dist_lines']['p90']}"))
    out.append(row(f"Cửa sổ W={w} quanh `use` giữ được phép kiểm", lambda c: f"{c['window_keeps_guard'][str(w)]['n']}/{c['window_keeps_guard'][str(w)]['den']} ({c['window_keeps_guard'][str(w)]['pct']}%)"))
    out.append(row("Lát cắt ngược từ `use` giữ được phép kiểm", lambda c: f"{c['slice_keeps_guard']['n']}/{c['slice_keeps_guard']['den']} ({c['slice_keeps_guard']['pct']}%)"))
    out.append(row("Lát cắt từ sink AST phủ chỗ sửa (`any_hunk`)", lambda c: f"{c['slice_covers_patch']['any_hunk']['n']} ({c['slice_covers_patch']['any_hunk']['pct']}%)"))
    out.append(row("Lát cắt từ 1 sink phủ trọn mọi hunk (`all_hunks`)", lambda c: f"{c['slice_covers_patch']['all_hunks']['n']} ({c['slice_covers_patch']['all_hunks']['pct']}%)"))
    out.append(row("Z3: phép kiểm chỉ so hằng / kích thước cục bộ", lambda c: f"{c['z3']['guard_local']['n']} ({c['z3']['guard_local']['pct_of_all']}%)"))
    out.append(row("Z3: cả hai vế đều nội hàm (`both_sides_local`)", lambda c: f"{c['z3']['both_sides_local']['n']} ({c['z3']['both_sides_local']['pct_of_all']}%)"))
    out.append(row("Độ dài lát cắt (lỗi / vá trung vị dòng)", lambda c: f"{c['slice_length']['median_lines_v']} / {c['slice_length']['median_lines_f']}"))
    out.append(row("Lát cắt bản vá nhiều ký tự hơn bản lỗi", lambda c: f"{c['slice_length']['f_longer_chars_pct']}%"))
    out.append(row("Số sink AST mỗi hàm (trung vị / p75 / p90)", lambda c: f"{c['ast_sinks_per_func']['v_median']} / {c['ast_sinks_per_func']['v_p75']} / {c['ast_sinks_per_func']['v_p90']}"))

    out += [
        "",
        "## 2. Chọn cỡ cửa sổ W và đơn vị trên `train` + `valid`",
        "",
        "| Cỡ W | `train` gọn hunk (%) | `valid` gọn hunk (%) | `train` giữ guard (%) | `valid` giữ guard (%) |",
        "|---:|---:|---:|---:|---:|",
    ]
    for cw in WINDOWS:
        sw = str(cw)
        out.append(
            f"| {cw} | {tr['window_hunk_local'][sw]['pct']} | {va['window_hunk_local'][sw]['pct']} | "
            f"{tr['window_keeps_guard'][sw]['pct']} | {va['window_keeps_guard'][sw]['pct']} |"
        )
    out.append(
        f"| **Lát cắt ngược** | – | – | **{tr['slice_keeps_guard']['pct']}** | **{va['slice_keeps_guard']['pct']}** |"
    )

    out += [
        "",
        "## 3. Tách riêng 4 nhóm của 148 cặp vá mới",
        "",
        "| Nhóm | n | `add_only` | `adds_guard` | `slice_covers_patch` | `z3_guard_local` | `z3_both_local` |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for grp in ("e7_post", "e5_post", "e7_pre", "e5_pre"):
        g = summary["post148_groups"][grp]
        out.append(
            f"| `{grp}` | {g['pairs']} | {g['kind_5']['add_only']['n']} ({g['kind_5']['add_only']['pct']}%) | "
            f"{g['adds_guard']['n']} ({g['adds_guard']['pct_of_all']}%) | "
            f"{g['slice_covers_patch']['any_hunk']['n']} ({g['slice_covers_patch']['any_hunk']['pct']}%) | "
            f"{g['z3']['guard_local']['n']} ({g['z3']['guard_local']['pct_of_all']}%) | "
            f"{g['z3']['both_sides_local']['n']} ({g['z3']['both_sides_local']['pct_of_all']}%) |"
        )

    for sname, title in (("test", "4. Nguồn neo trên 564 cặp test PrimeVul (NMS r=3, không chọn gì trên test)"),
                         ("post148", "5. Nguồn neo trên 148 cặp vá mới (NMS r=3)")):
        anc = summary["anchors"][sname]
        out += ["", f"## {title}", "",
                "| Nguồn neo | Nhóm | n | Hunk±2 Top-1 / 3 / 5 / 10 | Lát cắt từ neo `v` phủ sửa Top-1 / 3 / 5 | Lát cắt từ neo `f` phủ sửa Top-1 / 3 / 5 |",
                "|---|---|---:|---|---|---|"]
        for mname, md in anc.items():
            for grp in ("all", "changed", "add_only"):
                g = md[grp]
                h = g["hunk2"]
                sv = g["slice_hit_from_v"]
                sf = g["slice_hit_from_f"]
                out.append(
                    f"| `{mname}` | `{grp}` | {g['n']} | "
                    f"{h['1']} / {h['3']} / {h['5']} / {h['10']} | "
                    f"{sv['1']} / {sv['3']} / {sv['5']} | "
                    f"{sf['1']} / {sf['3']} / {sf['5']} |"
                )
        if "ast_sinks_all" in anc and "uncapped_all_sinks" in anc["ast_sinks_all"]:
            uc = anc["ast_sinks_all"]["uncapped_all_sinks"]
            out += ["", f"Dùng **toàn bộ sink AST** (không giới hạn K): `all` ({uc['all']['n']}): Hunk±2 {uc['all']['hunk2_pct']}%, "
                        f"`slice_covers_patch` {uc['all']['slice_covers_patch_pct']}% | `changed`: {uc['changed']['slice_covers_patch_pct']}% | "
                        f"`add_only`: {uc['add_only']['slice_covers_patch_pct']}%."]
    out.append("")
    return "\n".join(out)


def compute_window_coverage(splits_pairs: dict[str, list[dict]]) -> dict:
    """Measure function line length and fraction covered by a W-line window across splits (0 CU)."""
    res = {}
    for sp, pairs in splits_pairs.items():
        lens = [p["func_v"].count("\n") + 1 for p in pairs]
        n = len(lens)
        win_stats = {}
        for w in WINDOWS:
            full_n = sum(1 for x in lens if x <= w)
            fracs = sorted(min(1.0, w / max(x, 1)) * 100.0 for x in lens)
            med_frac = round(statistics.median(fracs), 1) if fracs else 0.0
            win_stats[str(w)] = {
                "full_covered_n": full_n,
                "full_covered_pct": _pct(full_n, n),
                "median_frac_pct": med_frac,
            }
        res[sp] = {
            "pairs": n,
            "median_lines_v": round(statistics.median(lens), 1) if lens else None,
            "p75_lines_v": _quantile(lens, 0.75),
            "p90_lines_v": _quantile(lens, 0.90),
            "windows": win_stats,
        }
    return res


def format_winfrac_md(wf: dict) -> str:
    """Render concise Vietnamese markdown table for window-to-function coverage (`d0_winfrac.md`)."""
    cols = [k for k in ("train", "valid", "test", "post148", "e7_post") if k in wf]
    labels = {"train": "`train`", "valid": "`valid`", "test": "`test`", "post148": "`post148`", "e7_post": "`e7_post`"}
    out = [
        "# Phần thân hàm lỗi mà cửa sổ W dòng phủ (D0)",
        "",
        "Sinh bởi `audit_d0_local.py`. Tỷ lệ phủ trên mỗi hàm lỗi = `min(1, W / số_dòng_hàm_lỗi)` (`func_v.count('\\n') + 1`).",
        "",
        "| Chỉ số | " + " | ".join(labels[c] for c in cols) + " |",
        "|---|" + "---:|" * len(cols),
        "| Số cặp | " + " | ".join(str(wf[c]["pairs"]) for c in cols) + " |",
        "| Trung vị số dòng của hàm lỗi | " + " | ".join(str(wf[c]["median_lines_v"]) for c in cols) + " |",
    ]
    for w in WINDOWS:
        sw = str(w)
        out.append(f"| Hàm ≤ {w} dòng (phủ trọn 100%) | " + " | ".join(f"{wf[c]['windows'][sw]['full_covered_pct']}%" for c in cols) + " |")
        out.append(f"| Phần hàm cửa sổ W={w} phủ (trung vị) | " + " | ".join(f"{wf[c]['windows'][sw]['median_frac_pct']}%" for c in cols) + " |")
    out.append("")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--primevul", default=str(REPO / "data" / "primevul"))
    ap.add_argument("--post148", default=str(EXP5 / "inputs" / "post_cutoff_148_pairs.jsonl"))
    ap.add_argument("--out", default=str(paths.run_dir("d0_audit")))
    ap.add_argument("--winfrac_only", action="store_true", help="Only compute and write d0_winfrac.{json,md} (seconds)")
    args = ap.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    log_path = out_dir / "d0_run.log"
    log_lines: list[str] = []

    def log(msg: str) -> None:
        print(msg, flush=True)
        log_lines.append(msg)

    t0 = time.time()
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    log(f"=== D0 Local Verification Audit | started {ts} ===")
    log(f"Python: {sys.version.split()[0]} | out_dir: {out_dir}")

    pv_dir = Path(args.primevul)
    raw_splits = {sp: load_primevul_pairs(pv_dir, sp) for sp in ("train", "valid", "test")}
    for sp, ps in raw_splits.items():
        log(f"[load] primevul_{sp}_paired.jsonl: {len(ps)} pairs")

    p148_raw = load_jsonl(Path(args.post148))
    p148_pairs = [
        {
            "pair_k": i,
            "pair_id": r["pair_id"],
            "source": r["source"],
            "project": r.get("project", ""),
            "cve": r.get("cve", ""),
            "func_v": r["func_v"],
            "func_f": r["func_f"],
        }
        for i, r in enumerate(p148_raw)
    ]
    log(f"[load] post_cutoff_148_pairs.jsonl: {len(p148_pairs)} pairs")

    winfrac = compute_window_coverage({
        "train": raw_splits["train"],
        "valid": raw_splits["valid"],
        "test": raw_splits["test"],
        "post148": p148_pairs,
        "e7_post": [p for p in p148_pairs if p["source"] == "e7_post"],
    })
    (out_dir / "d0_winfrac.json").write_text(json.dumps(winfrac, indent=1, ensure_ascii=False), encoding="utf-8")
    (out_dir / "d0_winfrac.md").write_text(format_winfrac_md(winfrac), encoding="utf-8")
    log(f"[winfrac] wrote d0_winfrac.json and d0_winfrac.md ({time.time() - t0:.1f}s)")
    if args.winfrac_only:
        return

    # Note explicitly that valid_pairs.jsonl lacks line_scores on disk
    vp_path = EXP5 / "inputs" / "valid_pairs.jsonl"
    if vp_path.exists():
        vp_rows = load_jsonl(vp_path)
        non_empty = sum(1 for r in vp_rows if r.get("line_scores"))
        log(f"[check] inputs/valid_pairs.jsonl: {len(vp_rows)} rows, non-empty line_scores={non_empty} -> no saved 5a scores on valid")

    # Load saved ModernBERT line scores for test and post148
    ev_path = paths.run_dir("eval_pv1_best") / "primevul_pair_lines.jsonl"
    an_path = paths.run_dir("slide_ModernBERT-base_2048_s0_pv1_anch") / "primevul_pair_lines.jsonl"
    b1_path = paths.run_dir("b1_modernbert_pv1") / "extra_pair_lines.jsonl"

    ev_sv, ev_sf = align_pair_line_scores(raw_splits["test"], ev_path, "eval_pv1_best", log)
    an_sv, an_sf = align_pair_line_scores(raw_splits["test"], an_path, "pv1_anch", log)
    b1_sv, b1_sf = align_post148_scores(p148_pairs, b1_path, log)

    # Analyze all splits
    analyzed = {}
    for sp in ("train", "valid", "test"):
        recs = []
        ps_list = raw_splits[sp]
        for idx_item, p in enumerate(ps_list, 1):
            recs.append(analyze_pair(
                p["func_v"], p["func_f"],
                meta={"pair_k": p["pair_k"], "idx_v": p["idx_v"], "idx_f": p["idx_f"], "project": p["project"]},
            ))
            if len(ps_list) >= 1000 and idx_item % 1000 == 0:
                log(f"[analyze] {sp}: {idx_item}/{len(ps_list)} ({time.time() - t0:.1f}s)")
        analyzed[sp] = recs
        log(f"[analyze] {sp}: {len(analyzed[sp])} pairs done ({time.time() - t0:.1f}s)")

    analyzed["post148"] = [
        analyze_pair(p["func_v"], p["func_f"], meta={"pair_k": p["pair_k"], "pair_id": p["pair_id"], "source": p["source"], "project": p["project"]})
        for p in p148_pairs
    ]
    log(f"[analyze] post148: {len(analyzed['post148'])} pairs done ({time.time() - t0:.1f}s)")

    split_sums = {sp: summarise_split(analyzed[sp]) for sp in ("train", "valid", "test", "post148")}
    post148_groups = {
        grp: summarise_split([r for r in analyzed["post148"] if r["source"] == grp])
        for grp in ("e7_post", "e5_post", "e7_pre", "e5_pre")
    }

    # Select unit and W strictly on train + valid BEFORE evaluating test anchors / stopping rule
    selection = select_unit_and_window(split_sums["train"], split_sums["valid"])
    log(f"[select] {selection['selection_rule']}")
    log(f"[select] local_pair_definition = {selection['local_pair_definition']}")

    # Stopping rule on 564 test pairs
    test_n = split_sums["test"]["pairs"]
    if selection["chosen_unit"] == "backward_slice":
        local_n = split_sums["test"]["slice_covers_patch"]["any_hunk"]["n"]
    else:
        local_n = split_sums["test"]["window_hunk_local"][str(selection["chosen_w"])]["n"]
    local_pct = _pct(local_n, test_n)
    triggered = (local_n * 3 < test_n)
    stopping = {
        "local_pairs": local_n,
        "total_pairs": test_n,
        "local_pct": local_pct,
        "threshold_pct": 33.3,
        "triggered": triggered,
    }
    log(f"[stop-check] test local pairs = {local_n}/{test_n} ({local_pct}%) vs threshold < 1/3 (33.3%) -> triggered={triggered}")

    # Evaluate anchor sources on valid (controls + AST sinks), test (all), and post148 (all)
    w = selection["chosen_w"]
    anchors = {
        "valid": eval_anchors([(p["func_v"], p["func_f"]) for p in raw_splits["valid"]], analyzed["valid"], w),
        "test": eval_anchors(
            [(p["func_v"], p["func_f"]) for p in raw_splits["test"]],
            analyzed["test"],
            w,
            scores_v_list={"eval_pv1_best": ev_sv, "pv1_anch": an_sv},
            scores_f_list={"eval_pv1_best": ev_sf, "pv1_anch": an_sf},
        ),
        "post148": eval_anchors(
            [(p["func_v"], p["func_f"]) for p in p148_pairs],
            analyzed["post148"],
            w,
            scores_v_list={"eval_pv1_best": b1_sv},
            scores_f_list={"eval_pv1_best": b1_sf},
        ),
    }
    log(f"[anchors] completed valid, test, post148 anchor tables ({time.time() - t0:.1f}s)")

    summary = {
        "timestamp": ts,
        "splits": split_sums,
        "post148_groups": post148_groups,
        "selection": selection,
        "stopping_rule": stopping,
        "anchors": anchors,
    }

    (out_dir / "d0_summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    (out_dir / "d0_report.md").write_text(format_report(summary), encoding="utf-8")
    (out_dir / "d0_examples.md").write_text(format_examples(raw_splits["test"], analyzed["test"], w, seed=0), encoding="utf-8")

    # Compact per-pair JSONL audit files for test and post148
    for fname, recs in (("d0_pairs_test.jsonl", analyzed["test"]), ("d0_pairs_post148.jsonl", analyzed["post148"])):
        with (out_dir / fname).open("w", encoding="utf-8") as fh:
            for r in recs:
                compact = {k: v for k, v in r.items() if k != "v_to_f"}
                fh.write(json.dumps(compact, ensure_ascii=False) + "\n")

    log(f"[done] wrote {out_dir} in {time.time() - t0:.1f}s")
    log_path.write_text("\n".join(log_lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
