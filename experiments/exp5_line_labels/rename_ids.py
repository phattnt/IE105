"""Roadmap step E5 (thu_nghiem/5p_doi_ten_dinh_danh): rename the identifiers of a C/C++ function pair (stdlib only).

Levels, each on top of the one before:
  a1_ten  rename every identifier that is not a C/C++ keyword, a fundamental type or a standard-library name;
          comments and string literals are kept as they are
  a2_chu  a1_ten, and drop comments, and replace each distinct string literal by "s<k>"
  a3_api  a2_chu, and rename the standard-library names too (only keywords and fundamental types are kept)

One mapping per pair, shared by both versions and by all levels.  Numbers are dealt in an order shuffled with a seed
taken from the pair id, so a number does not tell which version brought a name in.  The prefix gives the syntactic
role at first use: T (after struct/union/enum/class), K (all capitals), fn (just before "("), v (anything else).
Kept everywhere: `#include` lines, character literals, numbers, operators, whitespace.

    from rename_ids import rename_pair, check_pair
    new_v, new_f, info = rename_pair(func_v, func_f, "a1_ten", seed_key=pair_id)
"""
import difflib
import hashlib
import random
import re

LEVELS = ("a1_ten", "a2_chu", "a3_api")

TOKEN_RE = re.compile(r"""
   (?P<comment>//[^\n]*|/\*.*?\*/)
  |(?P<str>(?:u8|[uUL])?"(?:\\.|[^"\\\n])*")
  |(?P<chr>(?:u8|[uUL])?'(?:\\.|[^'\\\n])*')
  |(?P<num>\.?\d(?:[eEpP][+-]|[\w.])*)
  |(?P<id>[A-Za-z_$][\w$]*)
  |(?P<ws>\s+)
  |(?P<op>->\*?|\+\+|--|<<=|>>=|<=>|<<|>>|<=|>=|==|!=|&&|\|\||[-+*/%&|^]=|::|\.\.\.|\#\#|.)
""", re.S | re.X)

KEYWORDS = set("""
auto break case char const continue default do double else enum extern float for goto if inline int long register
restrict return short signed sizeof static struct switch typedef union unsigned void volatile while _Alignas _Alignof
_Atomic _Bool _Complex _Generic _Imaginary _Noreturn _Static_assert _Thread_local
alignas alignof and and_eq asm bitand bitor bool catch char8_t char16_t char32_t class compl concept consteval
constexpr constinit const_cast co_await co_return co_yield decltype delete dynamic_cast explicit export false final
friend mutable namespace new noexcept not not_eq nullptr operator or or_eq override private protected public
reinterpret_cast requires static_assert static_cast template this thread_local throw true try typeid typename using
virtual wchar_t xor xor_eq
__attribute__ __attribute __inline __inline__ __restrict __restrict__ __volatile__ __volatile __asm__ __asm
__extension__ __typeof__ __typeof typeof __alignof__ __func__ __FUNCTION__ __PRETTY_FUNCTION__ __FILE__ __LINE__
__VA_ARGS__ __label__ __thread __int128 __signed__ __const defined
""".split())
DIRECTIVES = set("include include_next import define undef if ifdef ifndef elif elifdef elifndef else endif error "
                 "warning pragma line".split())
FUNDAMENTAL = set("""
size_t ssize_t ptrdiff_t intptr_t uintptr_t intmax_t uintmax_t int8_t int16_t int32_t int64_t uint8_t uint16_t
uint32_t uint64_t off_t off64_t NULL
""".split())
STD_NAMES = set("""
memcpy memmove memset memcmp memchr memrchr memmem strcpy strncpy strcat strncat strlen strnlen strcmp strncmp strcoll
strchr strrchr strstr strcasestr strspn strcspn strpbrk strtok strtok_r strdup strndup strerror strerror_r strlcpy
strlcat strsep strcasecmp strncasecmp bzero bcopy bcmp explicit_bzero memset_s memcpy_s stpcpy stpncpy wcslen wcscpy
wcsncpy wmemcpy wmemset
malloc calloc realloc reallocarray free aligned_alloc posix_memalign memalign valloc alloca abort exit _exit atexit
atoi atol atoll atof strtol strtoul strtoll strtoull strtod strtof strtold strtoimax strtoumax abs labs llabs div
qsort bsearch rand srand random getenv setenv unsetenv system mkstemp realpath
printf fprintf sprintf snprintf vprintf vfprintf vsprintf vsnprintf asprintf vasprintf dprintf scanf fscanf sscanf
vsscanf puts fputs fputc putc putchar fgets fgetc getc getchar ungetc gets fopen fdopen freopen fclose fflush fread
fwrite fseek fseeko ftell ftello rewind feof ferror clearerr fileno perror remove rename tmpfile setvbuf setbuf
getline getdelim popen pclose
isalnum isalpha isascii isblank iscntrl isdigit isgraph islower isprint ispunct isspace isupper isxdigit tolower
toupper sqrt pow fabs floor ceil round lround log log2 log10 exp sin cos tan atan atan2 fmod fmin fmax isnan isinf
isfinite trunc
assert errno va_list va_start va_end va_arg va_copy offsetof
CHAR_BIT CHAR_MAX CHAR_MIN SCHAR_MAX SCHAR_MIN UCHAR_MAX SHRT_MAX SHRT_MIN USHRT_MAX INT_MAX INT_MIN UINT_MAX LONG_MAX
LONG_MIN ULONG_MAX LLONG_MAX LLONG_MIN ULLONG_MAX SIZE_MAX SSIZE_MAX PTRDIFF_MAX PTRDIFF_MIN INTPTR_MAX UINTPTR_MAX
INT8_MAX INT8_MIN INT16_MAX INT16_MIN INT32_MAX INT32_MIN INT64_MAX INT64_MIN UINT8_MAX UINT16_MAX UINT32_MAX
UINT64_MAX INTMAX_MAX UINTMAX_MAX INT64_C UINT64_C INT32_C UINT32_C PRId64 PRIu64 PRIx64 PRIX64 PRId32 PRIu32 PRIx32
PRIX32 PRIu8 PRIu16 PRIx8 PRIx16 PRIuPTR PRIxPTR PATH_MAX NAME_MAX BUFSIZ EOF FILENAME_MAX FLT_MAX DBL_MAX FLT_EPSILON
DBL_EPSILON FLT_MIN DBL_MIN HUGE_VAL INFINITY NAN M_PI RAND_MAX EXIT_SUCCESS EXIT_FAILURE SEEK_SET SEEK_CUR SEEK_END
EPERM ENOENT ESRCH EINTR EIO ENXIO E2BIG ENOEXEC EBADF ECHILD EAGAIN ENOMEM EACCES EFAULT EBUSY EEXIST EXDEV ENODEV
ENOTDIR EISDIR EINVAL ENFILE EMFILE ENOTTY EFBIG ENOSPC ESPIPE EROFS EMLINK EPIPE EDOM ERANGE EDEADLK ENAMETOOLONG
ENOLCK ENOSYS ENOTEMPTY ELOOP EWOULDBLOCK ENOMSG EOVERFLOW EILSEQ ENOTSUP EOPNOTSUPP ENOBUFS ETIMEDOUT ECONNRESET
ECONNREFUSED EINPROGRESS EALREADY EMSGSIZE EPROTO EBADMSG ECANCELED ENODATA ENOTCONN EADDRINUSE ENOTSOCK EHOSTUNREACH
ENETUNREACH
FILE stdin stdout stderr fpos_t time_t clock_t tm timespec timeval socklen_t pid_t uid_t gid_t mode_t dev_t ino_t
nlink_t sig_atomic_t wint_t jmp_buf
open close read write pread pwrite lseek fstat stat lstat fstatat access unlink mkdir rmdir chmod chown fchmod dup dup2
pipe fork execve execvp waitpid kill signal sigaction raise mmap munmap mprotect msync ioctl fcntl poll select socket
bind listen accept connect recv recvfrom recvmsg send sendto sendmsg shutdown getsockopt setsockopt getaddrinfo
freeaddrinfo inet_pton inet_ntop htons htonl ntohs ntohl sleep usleep nanosleep time clock clock_gettime gettimeofday
localtime localtime_r gmtime gmtime_r mktime strftime opendir readdir closedir getpid getuid geteuid sysconf
pthread_create pthread_join pthread_mutex_lock pthread_mutex_unlock pthread_mutex_init pthread_mutex_destroy
pthread_cond_wait pthread_cond_signal pthread_cond_broadcast pthread_self dlopen dlsym dlclose iconv setjmp longjmp
std
""".split())
STD_PREFIXES = ("__builtin_", "__sync_", "__atomic_")
TAG_WORDS = {"struct", "union", "enum", "class"}
ALL_CAPS = re.compile(r"[A-Z_][A-Z0-9_]+")
GENERATED = re.compile(r"(?:T|K|fn|v)\d+")   # an original name of this shape may map to itself by chance


def tokenize(code):
    """List of [kind, text]; ''.join(texts) == code.  Kinds: comment str chr num id ws op kw hdr."""
    toks = [[m.lastgroup, m.group()] for m in TOKEN_RE.finditer(code)]
    out, i, line_start = [], 0, True
    while i < len(toks):
        kind, text = toks[i]
        if kind == "op" and text == "#" and line_start:
            out.append(toks[i])
            j = i + 1
            while j < len(toks) and toks[j][0] == "ws" and "\n" not in toks[j][1]:
                out.append(toks[j])
                j += 1
            if j < len(toks) and toks[j][0] == "id" and toks[j][1] in DIRECTIVES:
                out.append(["kw", toks[j][1]])
                if toks[j][1] in ("include", "include_next", "import"):
                    k, rest = j + 1, ""
                    while k < len(toks) and not (toks[k][0] == "ws" and "\n" in toks[k][1]):
                        rest += toks[k][1]
                        k += 1
                    if rest:
                        out.append(["hdr", rest])
                    i, line_start = k, False
                    continue
                j += 1
            i, line_start = j, False
            continue
        if kind == "id" and text in KEYWORDS:
            kind = "kw"
        out.append([kind, text])
        if kind == "ws":
            line_start = line_start or "\n" in text
        elif kind != "comment":
            line_start = False
        i += 1
    return out


def _sig(toks):
    """Indices of tokens that are not whitespace or comments."""
    return [i for i, t in enumerate(toks) if t[0] not in ("ws", "comment")]


def std_qualified_names(*token_lists):
    """Names reached through std:: (std::a, std::a::b) anywhere in the given token lists.  Kept as a property of the
    name, not of one occurrence, so that the old -> new map stays one-to-one."""
    names = set()
    for toks in token_lists:
        sig = _sig(toks)
        keep = set()
        for n in range(2, len(sig)):
            i, p1, p2 = sig[n], sig[n - 1], sig[n - 2]
            if toks[i][0] == "id" and toks[p1] == ["op", "::"] and toks[p2][0] == "id" and (toks[p2][1] == "std" or p2 in keep):
                keep.add(i)
                names.add(toks[i][1])
    return names


def _role(toks, sig, n):
    name = toks[sig[n]][1]
    prev = toks[sig[n - 1]] if n > 0 else None
    nxt = toks[sig[n + 1]] if n + 1 < len(sig) else None
    if prev is not None and prev[0] == "kw" and prev[1] in TAG_WORDS:
        return "T"
    if ALL_CAPS.fullmatch(name):
        return "K"
    if nxt is not None and nxt == ["op", "("]:
        return "fn"
    return "v"


def is_std(name):
    return name in STD_NAMES or name.startswith(STD_PREFIXES)


def kept(name, level, std_qualified=False):
    """True when `name` (an id token) stays as it is at `level`."""
    if name in KEYWORDS or name in FUNDAMENTAL:
        return True
    if level in ("a1_ten", "a2_chu"):
        return is_std(name) or std_qualified
    return False


def _seed(key, what):
    return int(hashlib.sha1(f"{key}|{what}".encode("utf-8")).hexdigest()[:12], 16)


def build_mapping(toks_v, toks_f, seed_key):
    """name -> new name for every id of either version (the a3_api set), plus string literal -> placeholder."""
    roles = {}
    for toks in (toks_v, toks_f):
        sig = _sig(toks)
        for n, i in enumerate(sig):
            if toks[i][0] == "id" and toks[i][1] not in FUNDAMENTAL and toks[i][1] not in roles:
                roles[toks[i][1]] = _role(toks, sig, n)
    names = {}
    for role in ("T", "K", "fn", "v"):
        group = sorted(nm for nm, r in roles.items() if r == role)
        random.Random(_seed(seed_key, role)).shuffle(group)
        for k, nm in enumerate(group, 1):
            names[nm] = f"{role}{k}"
    strs = sorted({t[1] for toks in (toks_v, toks_f) for t in toks if t[0] == "str"})
    random.Random(_seed(seed_key, "str")).shuffle(strs)
    return names, {s: f'"s{k}"' for k, s in enumerate(strs, 1)}


def _render(toks, level, names, strs, stdq):
    out = []
    i = 0
    while i < len(toks):
        kind, text = toks[i]
        if kind == "comment" and level != "a1_ten":
            tail = "".join(out).rsplit("\n", 1)[-1]
            if tail.strip() == "":
                # whole-line comment: drop its indentation and the line break after it
                while out and out[-1].strip() == "" and "\n" not in out[-1]:
                    out.pop()
                if out and out[-1].strip() == "" and "\n" in out[-1]:
                    out[-1] = out[-1][: out[-1].rfind("\n") + 1]
                if i + 1 < len(toks) and toks[i + 1][0] == "ws" and "\n" in toks[i + 1][1]:
                    toks_next = toks[i + 1][1]
                    rest = toks_next[toks_next.index("\n") + 1:]
                    if rest:
                        out.append(rest)
                    i += 2
                    continue
            else:
                # comment after code on the same line: drop it and the spaces before it, keep tokens apart
                while out and out[-1].strip() == "" and "\n" not in out[-1]:
                    out.pop()
                if i + 1 < len(toks) and toks[i + 1][0] != "ws":
                    out.append(" ")
            i += 1
            continue
        if kind == "id" and not kept(text, level, text in stdq):
            out.append(names[text])
        elif kind == "str" and level != "a1_ten":
            out.append(strs[text])
        else:
            out.append(text)
        i += 1
    return "".join(out)


def rename_pair(func_v, func_f, level, seed_key):
    """Renamed (func_v, func_f) at `level` and a small dict of counts."""
    if level not in LEVELS:
        raise ValueError(level)
    tv, tf = tokenize(func_v), tokenize(func_f)
    names, strs = build_mapping(tv, tf, seed_key)
    stdq = std_qualified_names(tv, tf)
    new_v, new_f = _render(tv, level, names, strs, stdq), _render(tf, level, names, strs, stdq)
    ids = {t[1] for toks in (tv, tf) for t in toks if t[0] == "id"}
    info = {"ids": len(ids), "renamed": sum(not kept(nm, level, nm in stdq) for nm in ids),
            "strings_replaced": 0 if level == "a1_ten" else len(strs),
            "comments_dropped": 0 if level == "a1_ten" else sum(t[0] == "comment" for toks in (tv, tf) for t in toks)}
    return new_v, new_f, info


def sig_texts(code):
    """(kind, text) of every token that is not whitespace or a comment."""
    toks = tokenize(code)
    return [(toks[i][0], toks[i][1]) for i in _sig(toks)]


def guard_count(code):
    """Number of `if` plus comparison operators outside comments and strings (for the 'more checks' rule)."""
    return sum(1 for k, t in sig_texts(code) if (k == "kw" and t == "if") or (k == "op" and t in ("<", ">", "<=", ">=", "==", "!=")))


def check_pair(func_v, func_f, new_v, new_f, level):
    """List of problems (empty when the renamed pair is a faithful copy).  Checks, on tokens that are not whitespace
    or comments: same count and kinds; the old -> new text map is a bijection over both versions (so every edit
    between the versions is kept); difflib opcodes between the versions are unchanged; no original name survives
    unless it is kept at this level; comments are gone from a2_chu/a3_api; the two versions still differ."""
    errs = []
    ov, of_, nv, nf = sig_texts(func_v), sig_texts(func_f), sig_texts(new_v), sig_texts(new_f)
    for tag, o, n in (("v", ov, nv), ("f", of_, nf)):
        if len(o) != len(n):
            errs.append(f"{tag}: {len(o)} -> {len(n)} tokens")
        elif any(a[0] != b[0] for a, b in zip(o, n)):
            errs.append(f"{tag}: token kinds differ")
    if errs:
        return errs
    fwd, back = {}, {}
    for a, b in zip(ov + of_, nv + nf):
        if fwd.setdefault(a, b) != b or back.setdefault(b, a) != a:
            errs.append(f"not a bijection at {a!r} -> {b!r}")
            break
        if a[0] not in ("id", "str") and a != b:
            errs.append(f"non-name token changed: {a!r} -> {b!r}")
            break
        if a[0] == "str" and level == "a1_ten" and a != b:
            errs.append(f"string changed at a1_ten: {a!r}")
            break
    stdq = std_qualified_names(tokenize(func_v), tokenize(func_f))
    for a, b in zip(ov + of_, nv + nf):
        if a[0] == "id" and a == b and not kept(a[1], level, a[1] in stdq) and not GENERATED.fullmatch(a[1]):
            errs.append(f"name survived: {a[1]}")
            break
        if a[0] == "id" and a != b and kept(a[1], level, a[1] in stdq):
            errs.append(f"kept name renamed: {a[1]}")
            break
    op_old = difflib.SequenceMatcher(None, ov, of_, autojunk=False).get_opcodes()
    op_new = difflib.SequenceMatcher(None, nv, nf, autojunk=False).get_opcodes()
    if op_old != op_new:
        errs.append("diff between the versions changed")
    if level != "a1_ten" and any(k == "comment" for k, _ in (tuple(t) for t in tokenize(new_v) + tokenize(new_f))):
        errs.append("comment left at " + level)
    if nv == nf:
        errs.append("versions became identical")
    return errs
