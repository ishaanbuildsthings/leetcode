"""Ops a template gets for free from ones it already has, added to every template.* / sparse.* / letters.* file as it is
written (note_lang.write_template) and by the rewrite pass (python3 note_lang.py):

  pop(), popLeft()                       on everything with cut, pointGet and size: read the end value, cut it out
  hashAll()                              on everything with rangeHash (dense files): rangeHash of the whole array
  hashAllReversed()                      on everything with rangeHashReversed (dense files): the same, reversed
  sumAll(), minAll(), maxAll(), gcdAll(), xorAll(), andAll(), orAll()   on everything with the range op: O(1) off the
                                         root where a treap keeps it, else the range op over everything (a sparse
                                         file: over all of a[lo..hi], untouched indices counting as 0)
  longestPalCenteredAtI(i)               on everything with isPalindrome (dense files): (l, r) by a binary search on the
  longestPalCenteredAtIPlusOne(i)        radius, log N calls of isPalindrome

They are left out of folder names (note_lang.FREE_OPS), like getAll and size.
"""
import math
import re
import textwrap

from bounds import _bounds, _cpp_class, _py_class, _wrap_raises
from empty_note import RANGE

FACTORS = {"1": 1, "N": 2e5, "log(N)": math.log2(2e5), "log^2(N)": math.log2(2e5) ** 2, "sqrt(N)": math.sqrt(2e5),
           "sqrt(NlogN)": math.sqrt(2e5 * math.log2(2e5)), "sqrt(N/logN)": math.sqrt(2e5 / math.log2(2e5)),
           "log(U)": math.log2(1e9), "log(log(U))": math.log2(math.log2(1e9)), "U": 1e9, "U/64": 1e9 / 64,
           "log64(U)": math.log2(1e9) / 6}


def _split(cost):
    m = re.match(r"(.*?)((?: amortized| expected)?(?: \?)?)$", cost)
    return m.group(1), m.group(2)


def _value(cost):
    body = _split(cost)[0]
    return sum(math.prod(FACTORS[f] if f in FACTORS else float(f) for f in term.split("*")) for term in body.split("+"))


def _max_cost(a, b):
    """the larger of two costs, with the weaker guarantee of the two (amortized / expected / ?)"""
    body = _split(a)[0] if _value(a) >= _value(b) else _split(b)[0]
    suffix = " amortized" if "amortized" in a + b else " expected" if "expected" in a + b else ""
    return body + suffix + (" ?" if "?" in a + b else "")


def _times_log(cost):
    """cost * log(N): a walk of log N steps, each costing cost"""
    body, suffix = _split(cost)
    terms = []
    for term in body.split("+"):
        fs = term.split("*")
        assert "log^2(N)" not in fs, f"can't write log^3(N): {cost}"
        if "log(N)" in fs:
            fs[fs.index("log(N)")] = "log^2(N)"
        elif fs == ["1"]:
            fs = ["log(N)"]
        else:
            fs = ["log(N)"] + fs
        terms.append("*".join(fs))
    return "+".join(terms) + suffix


def _header(text, cm):
    ops = re.search(rf"^{re.escape(cm)} @operations: (.*)$", text, re.M)
    costs = dict(re.findall(rf"^{re.escape(cm)}   (\w+): (.+?)\s*$", text, re.M))
    return ops, costs


def _classes(text, lang):
    pat = r"^class \w+" if lang == "py" else r"^(?:template <[^>]*>\n)?struct \w+"
    starts = [m.start() for m in re.finditer(pat, text, re.M)]
    return [(s, starts[k + 1] if k + 1 < len(starts) else len(text)) for k, s in enumerate(starts)]


def _has(cls, lang, name):
    return re.search(rf"^    def {name}\(self\b" if lang == "py" else rf"^    [\w:<>, *&]+ {name}\(", cls, re.M) is not None


def _length(cls, lang):
    """how the class spells its current length: size() when it has one, else its n member; None if neither"""
    if _has(cls, lang, "size"):
        return "self.size()" if lang == "py" else "size()"
    if lang == "py" and re.search(r"self\.n = ", cls):
        return "self.n"
    if lang == "cpp" and re.search(r"^    (?:int|long long) n[,;]| n = ", cls, re.M):
        return "n"
    return None


def _insert(cls, lang, block):
    """block added to the class before its internals marker, else after its last method"""
    m = re.search(r"^    (?:#|//) ---- internals", cls, re.M)
    if m:
        return cls[:m.start()] + block + "\n" + cls[m.start():]
    if lang == "cpp":
        k = cls.rfind("\n};")
        assert k != -1, "struct without a closing };"
        return cls[:k].rstrip("\n") + "\n\n" + block + cls[k:]
    # after the class's last line of code (a method body line, not just its def line, which would split the method open)
    body = cls.rstrip("\n")
    assert re.search(r"^    \S", body, re.M), "class without methods"
    return body + "\n\n" + block.rstrip("\n") + cls[len(body):]


def _pop_block(lang, cost):
    if lang == "py":
        return f'''    # O({cost}) -- remove a[size()-1] and return it; needs size() >= 1, else raises IndexError
    def pop(self):
        n = self.size()
        if n < 1:
            raise IndexError("pop: needs size() >= 1")
        v = self.pointGet(n - 1)
        self.cut(n - 1, n - 1)
        return v

    # O({cost}) -- remove a[0] and return it (every index shifts down by 1); needs size() >= 1, else raises IndexError
    def popLeft(self):
        if self.size() < 1:
            raise IndexError("popLeft: needs size() >= 1")
        v = self.pointGet(0)
        self.cut(0, 0)
        return v
'''
    return f'''    // O({cost}) -- remove a[size()-1] and return it; needs size() >= 1, else throws out_of_range
    T pop() {{
        auto n = size();
        if (n < 1) throw out_of_range("pop: needs size() >= 1");
        T v = pointGet(n - 1);
        cut(n - 1, n - 1);
        return v;
    }}

    // O({cost}) -- remove a[0] and return it (every index shifts down by 1); needs size() >= 1, else throws out_of_range
    T popLeft() {{
        if (size() < 1) throw out_of_range("popLeft: needs size() >= 1");
        T v = pointGet(0);
        cut(0, 0);
        return v;
    }}
'''


def _root_hash(cls, lang):
    """the O(1) expression for the whole array's hash when the structure keeps it at a root (treaps: the root node's
    forward hash), else None"""
    if lang == "py":
        m = re.search(r"    def rangeHash\(self, l, r\):(.*?)\n    def ", cls, re.S)
        if m and "res = self.fh[b]" in m.group(1) and re.search(r"self\.root = ", cls):
            return "self.fh[self.root]"
        return None
    m = re.search(r" rangeHash\((?:int|long long) l, (?:int|long long) r\)[^{]*\{(.*?)\n    \}", cls, re.S)
    if m and "U64 res = nd[b].fh;" in m.group(1) and re.search(r"^    int root\b", cls, re.M):
        return "nd[root].fh"
    return None


def _root_hash_rev(cls, lang):
    """the O(1) expression for the whole array's reversed hash when the structure keeps it at a root (treaps: the root
    node's backward hash), else None"""
    if lang == "py":
        m = re.search(r"    def rangeHashReversed\(self, l, r\):(.*?)\n    def ", cls, re.S)
        if m and "res = self.bh[b]" in m.group(1) and re.search(r"self\.root = ", cls):
            return "self.bh[self.root]"
        return None
    m = re.search(r" rangeHashReversed\((?:int|long long) l, (?:int|long long) r\)[^{]*\{(.*?)\n    \}", cls, re.S)
    if m and "U64 res = nd[b].bh;" in m.group(1) and re.search(r"^    int root\b", cls, re.M):
        return "nd[root].bh"
    return None


AGGREGATES = {"rangeSum": ("sumAll", "sum"), "rangeMin": ("minAll", "min"), "rangeMax": ("maxAll", "max"),
              "rangeGcd": ("gcdAll", "gcd"), "rangeXorQuery": ("xorAll", "xor"), "rangeAndQuery": ("andAll", "AND"),
              "rangeOrQuery": ("orAll", "OR")}
ROOTS_PY = {"b": "self.root", "be": "self.rE", "bo": "self.rO"}
ROOTS_CPP = {"b": "root", "be": "rE", "bo": "rO"}


def _root_aggregate(cls, lang, op):
    """the O(1) expression for op over the whole array when the structure keeps it at its root(s): the "res = ..." line
    of op's body with the range's node(s) replaced by the root(s) (treaps, treap pairs); else None"""
    if lang == "py":
        m = re.search(rf"    def {op}\(self, l, r\):(.*?)\n    def ", cls, re.S)
        if not m:
            return None
        line = re.search(r"^        res = (.+)$", m.group(1), re.M)
        if not line or not re.fullmatch(r"[\w.\[\]()+^&|\s]+", line.group(1)):
            return None
        expr, used = line.group(1), set(re.findall(r"\[(b|be|bo)\]", line.group(1)))
        if not used or set(re.findall(r"[A-Za-z_]\w*", re.sub(r"self\.\w+", "", expr))) - {"b", "be", "bo"}:
            return None  # (anything but the structure's arrays and the range's nodes: not a plain root read)
        for var in used:
            if not re.search(rf"{re.escape(ROOTS_PY[var])} = ", cls):
                return None
            expr = re.sub(rf"\[{var}\]", f"[{ROOTS_PY[var]}]", expr)
        return expr
    m = re.search(rf" {op}\((?:int|long long) l, (?:int|long long) r\)[^{{]*\{{(.*?)\n    \}}", cls, re.S)
    if not m:
        return None
    line = re.search(r"^        (?:[\w:<> ]+ )?res = (.+);$", m.group(1), re.M)
    if not line or not re.fullmatch(r"[\w.\[\]()+^&|\s]+", line.group(1)):
        return None
    expr, used = line.group(1), set(re.findall(r"nd\[(b|be|bo)\]", line.group(1)))
    if not used or set(re.findall(r"[A-Za-z_]\w*", re.sub(r"\.\w+", "", expr))) - {"nd", "b", "be", "bo"}:
        return None  # (anything but the node arrays and the range's nodes: not a plain root read)
    for var in used:
        if not re.search(rf"^    int (?:\w+(?: = \d+)?, )*{ROOTS_CPP[var]}\b", cls, re.M):
            return None
        expr = expr.replace(f"nd[{var}]", f"nd[{ROOTS_CPP[var]}]")
    return expr


def _aggregate_block(lang, op, name, word, cost, length, root=None):
    where = "read off the root" if root else f"{op}(0, n - 1)"
    body = root if root else (f"self.{op}(0, {length} - 1)" if lang == "py" else f"{op}(0, {length} - 1)")
    if lang == "py":
        return f'''    # O({cost}) -- {word} of the whole array a[0..n-1] ({where}); needs n >= 1, else raises IndexError
    def {name}(self):
        if {length} < 1:
            raise IndexError("{name}: needs n >= 1")
        return {body}
'''
    return f'''    // O({cost}) -- {word} of the whole array a[0..n-1] ({where}); needs n >= 1, else throws out_of_range
    auto {name}() {{
        if ({length} < 1) throw out_of_range("{name}: needs n >= 1");
        return {body};
    }}
'''


def _sparse_aggregate_block(lang, op, name, word, cost, lo, hi, note):
    """the whole-array version of op in a sparse class: op over all of a[lo..hi] (lo, hi: how the class spells them)"""
    if lang == "py":
        return f'''    # O({cost}) -- {word} of the whole array a[lo..hi] ({op}(lo, hi)); {note}
    def {name}(self):
        return self.{op}({lo}, {hi})
'''
    return f'''    // O({cost}) -- {word} of the whole array a[lo..hi] ({op}(lo, hi)); {note}
    auto {name}() {{ return {op}({lo}, {hi}); }}
'''


def _hash_all_block(lang, cost, length, root=None):
    if root:
        if lang == "py":
            return f'''    # O(1) -- hash of the whole array a[0..n-1], read off the root: the same base and mod as rangeHash (shared by every
    # structure this run, so it compares with another one's hashes); needs n >= 1, else raises IndexError
    def hashAll(self):
        if {length} < 1:
            raise IndexError("hashAll: needs n >= 1")
        return {root}
'''
        return f'''    // O(1) -- hash of the whole array a[0..n-1], read off the root: the same base and mod as rangeHash (shared by every
    // structure this run, so it compares with another one's hashes); needs n >= 1, else throws out_of_range
    auto hashAll() {{
        if ({length} < 1) throw out_of_range("hashAll: needs n >= 1");
        return {root};
    }}
'''
    if lang == "py":
        return f'''    # O({cost}) -- hash of the whole array a[0..n-1]: the same base and mod as rangeHash (shared by every structure
    # this run, so it compares with another one's hashes); needs n >= 1, else raises IndexError
    def hashAll(self):
        if {length} < 1:
            raise IndexError("hashAll: needs n >= 1")
        return self.rangeHash(0, {length} - 1)
'''
    return f'''    // O({cost}) -- hash of the whole array a[0..n-1]: the same base and mod as rangeHash (shared by every structure
    // this run, so it compares with another one's hashes); needs n >= 1, else throws out_of_range
    auto hashAll() {{
        if ({length} < 1) throw out_of_range("hashAll: needs n >= 1");
        return rangeHash(0, {length} - 1);
    }}
'''


def _hash_all_rev_block(lang, cost, length, root=None):
    cm = "#" if lang == "py" else "//"
    where = "read off the root" if root else "rangeHashReversed(0, n - 1)"
    call = "self.rangeHashReversed" if lang == "py" else "rangeHashReversed"
    body = root or f"{call}(0, {length} - 1)"
    error = "raises IndexError" if lang == "py" else "throws out_of_range"
    text = (f"O({cost}) -- hash of the whole array reversed, a[n-1], ..., a[0] ({where}); it uses the same base and mod"
            f" as rangeHash, so it equals rangeHash of any range holding those values in that order (and any"
            f" structure's hashes this run); needs n >= 1, else {error}")
    comment = textwrap.fill(text, 120, initial_indent=f"    {cm} ", subsequent_indent=f"    {cm} ",
                            break_long_words=False, break_on_hyphens=False) + "\n"
    if lang == "py":
        return comment + f'''    def hashAllReversed(self):
        if {length} < 1:
            raise IndexError("hashAllReversed: needs n >= 1")
        return {body}
'''
    return comment + f'''    auto hashAllReversed() {{
        if ({length} < 1) throw out_of_range("hashAllReversed: needs n >= 1");
        return {body};
    }}
'''


def remove_hash_all_reversed(text, lang):
    """text without hashAllReversed (its method and header lines), so it can be re-added"""
    cm = "#" if lang == "py" else "//"
    m, _ = _header(text, cm)
    if not m or " hashAllReversed " not in " " + m.group(1) + " ":
        return text
    end = r"        return [^\n]*\n\n?" if lang == "py" else r"        return [^\n]*;\n    \}\n\n?"
    pat = rf"    {re.escape(cm)} O\([^\n]*\) -- hash of the whole array reversed.*?hashAllReversed\(.*?{end}"
    text, k = re.subn(pat, "", text, count=1, flags=re.S)
    assert k == 1, "hashAllReversed block not found"
    ops = [o for o in m.group(1).split() if o != "hashAllReversed"]
    text = text.replace(m.group(0), f"{cm} @operations: {' '.join(ops)}", 1)
    return re.sub(rf"^{re.escape(cm)}   hashAllReversed: .*\n", "", text, count=1, flags=re.M)


def _pal_block(lang, cost, length):
    if lang == "py":
        return f'''    # O({cost}) -- (l, r) of the longest odd palindrome a[l..r] centred on a[i] (at least (i, i)): a binary search on
    # its radius, log N calls of isPalindrome; needs 0 <= i < n, else raises IndexError
    def longestPalCenteredAtI(self, i):
        n = {length}
        if not 0 <= i < n:
            raise IndexError(f"longestPalCenteredAtI: needs 0 <= i < n, got i = {{i}}, n = {{n}}")
        lo, hi = 0, min(i, n - 1 - i)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.isPalindrome(i - mid, i + mid):
                lo = mid
            else:
                hi = mid - 1
        return i - lo, i + lo

    # O({cost}) -- (l, r) of the longest even palindrome a[l..r] centred between a[i] and a[i+1]; (i + 1, i), the empty
    # range, when there is none (so also for i = n - 1): a binary search on its radius, log N calls of isPalindrome;
    # needs 0 <= i < n, else raises IndexError
    def longestPalCenteredAtIPlusOne(self, i):
        n = {length}
        if not 0 <= i < n:
            raise IndexError(f"longestPalCenteredAtIPlusOne: needs 0 <= i < n, got i = {{i}}, n = {{n}}")
        lo, hi = 0, min(i + 1, n - 1 - i)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.isPalindrome(i - mid + 1, i + mid):
                lo = mid
            else:
                hi = mid - 1
        return i - lo + 1, i + lo
'''
    return f'''    // O({cost}) -- (l, r) of the longest odd palindrome a[l..r] centred on a[i] (at least (i, i)): a binary search on
    // its radius, log N calls of isPalindrome; needs 0 <= i < n, else throws out_of_range
    pair<long long, long long> longestPalCenteredAtI(long long i) {{
        long long len = {length};
        if (i < 0 || i >= len) throw out_of_range("longestPalCenteredAtI: needs 0 <= i < n");
        long long lo = 0, hi = min(i, len - 1 - i);
        while (lo < hi) {{
            long long mid = (lo + hi + 1) / 2;
            if (isPalindrome(i - mid, i + mid)) lo = mid;
            else hi = mid - 1;
        }}
        return {{i - lo, i + lo}};
    }}

    // O({cost}) -- (l, r) of the longest even palindrome a[l..r] centred between a[i] and a[i+1]; (i + 1, i), the empty
    // range, when there is none (so also for i = n - 1): a binary search on its radius, log N calls of isPalindrome;
    // needs 0 <= i < n, else throws out_of_range
    pair<long long, long long> longestPalCenteredAtIPlusOne(long long i) {{
        long long len = {length};
        if (i < 0 || i >= len) throw out_of_range("longestPalCenteredAtIPlusOne: needs 0 <= i < n");
        long long lo = 0, hi = min(i + 1, len - 1 - i);
        while (lo < hi) {{
            long long mid = (lo + hi + 1) / 2;
            if (isPalindrome(i - mid + 1, i + mid)) lo = mid;
            else hi = mid - 1;
        }}
        return {{i - lo + 1, i + lo}};
    }}
'''


def _lex_block(lang, lcp_cost, cmp_cost, length):
    if lang == "py":
        return f'''    # O({lcp_cost}) -- how many values match going right from a[i] and a[j]: the largest k with
    # a[i..i+k-1] == a[j..j+k-1] (0 when a[i] != a[j]; i == j gives n - i): a binary search on k, log N calls of
    # rangesEqual; needs 0 <= i < n and 0 <= j < n, else raises IndexError
    def longestCommonPrefix(self, i, j):
        n = {length}
        if not (0 <= i < n and 0 <= j < n):
            raise IndexError(f"longestCommonPrefix: needs 0 <= i < n and 0 <= j < n, got i = {{i}}, j = {{j}}, n = {{n}}")
        lo, hi = 0, n - max(i, j)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.rangesEqual(i, i + mid - 1, j, j + mid - 1):
                lo = mid
            else:
                hi = mid - 1
        return lo

    # O({cmp_cost}) -- compares a[l1..r1] with a[l2..r2] lexicographically: 1 if the first is greater, 0 if they are
    # equal, -1 if it is smaller (a proper prefix is the smaller one), not a bool: a binary search for the first
    # difference (log N calls of rangesEqual), then pointGet on both sides of it
    def isLexicographicallyGreater(self, l1, r1, l2, r2):
        len1, len2 = r1 - l1 + 1, r2 - l2 + 1
        shorter = min(len1, len2)
        lo, hi = 0, shorter
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.rangesEqual(l1, l1 + mid - 1, l2, l2 + mid - 1):
                lo = mid
            else:
                hi = mid - 1
        if lo == shorter:
            return (len1 > len2) - (len1 < len2)
        return 1 if self.pointGet(l1 + lo) > self.pointGet(l2 + lo) else -1
'''
    return f'''    // O({lcp_cost}) -- how many values match going right from a[i] and a[j]: the largest k with
    // a[i..i+k-1] == a[j..j+k-1] (0 when a[i] != a[j]; i == j gives n - i): a binary search on k, log N calls of
    // rangesEqual; needs 0 <= i < n and 0 <= j < n, else throws out_of_range
    long long longestCommonPrefix(long long i, long long j) {{
        long long len = {length};
        if (i < 0 || i >= len || j < 0 || j >= len)
            throw out_of_range("longestCommonPrefix: needs 0 <= i < n and 0 <= j < n");
        long long lo = 0, hi = len - max(i, j);
        while (lo < hi) {{
            long long mid = (lo + hi + 1) / 2;
            if (rangesEqual(i, i + mid - 1, j, j + mid - 1)) lo = mid;
            else hi = mid - 1;
        }}
        return lo;
    }}

    // O({cmp_cost}) -- compares a[l1..r1] with a[l2..r2] lexicographically: 1 if the first is greater, 0 if they are
    // equal, -1 if it is smaller (a proper prefix is the smaller one), not a bool: a binary search for the first
    // difference (log N calls of rangesEqual), then pointGet on both sides of it
    int isLexicographicallyGreater(long long l1, long long r1, long long l2, long long r2) {{
        long long len1 = r1 - l1 + 1, len2 = r2 - l2 + 1, shorter = min(len1, len2);
        long long lo = 0, hi = shorter;
        while (lo < hi) {{
            long long mid = (lo + hi + 1) / 2;
            if (rangesEqual(l1, l1 + mid - 1, l2, l2 + mid - 1)) lo = mid;
            else hi = mid - 1;
        }}
        if (lo == shorter) return (len1 > len2) - (len1 < len2);
        return pointGet(l1 + lo) > pointGet(l2 + lo) ? 1 : -1;
    }}
'''


LEX_OPS = ("longestCommonPrefix", "isLexicographicallyGreater")


def add_lex_ops(text, lang):
    """longestCommonPrefix(i, j) and isLexicographicallyGreater(l1, r1, l2, r2) on every dense class with rangesEqual and
    pointGet: a binary search for the first difference, log N calls of rangesEqual"""
    cm = "#" if lang == "py" else "//"
    m, costs = _header(text, cm)
    if not m:
        return text
    ops = set(m.group(1).split())
    if not {"rangesEqual", "pointGet"} <= ops or "longestCommonPrefix" in ops:
        return text
    if re.search(rf"^{re.escape(cm)}   layout: sparse$", text, re.M):
        return text
    lcp_cost = _times_log(costs["rangesEqual"])
    cmp_cost = _max_cost(lcp_cost, costs["pointGet"])
    out, last, added = [], 0, False
    for s, e in _classes(text, lang):
        cls = text[s:e]
        length = _length(cls, lang)
        if length is not None and all(_has(cls, lang, x) for x in ("rangesEqual", "pointGet")):
            block = _lex_block(lang, lcp_cost, cmp_cost, length)
            b = _bounds(cls, lang, False)
            if b is not None:  # (the range check on the compare, written the way add_bounds writes it, so it runs again unchanged)
                block = _py_class(block, {"isLexicographicallyGreater"}, b) if lang == "py" else _cpp_class(block, {"isLexicographicallyGreater"}, b)
                block = _wrap_raises(block) if lang == "py" else block
            cls = _insert(cls, lang, block)
            added = True
        out.append(text[last:s])
        out.append(cls)
        last = e
    out.append(text[last:])
    if not added:
        return text
    text = "".join(out)
    text = text.replace(m.group(0), f"{cm} @operations: {' '.join(sorted(ops | set(LEX_OPS)))}", 1)
    lines = f"{cm}   longestCommonPrefix: {lcp_cost}\n{cm}   isLexicographicallyGreater: {cmp_cost}\n"
    return re.sub(rf"^({re.escape(cm)}   build: )", lambda mm: lines + mm.group(1), text, count=1, flags=re.M)


def add_derived_ops(text, lang):
    return add_lex_ops(_add_derived_ops(text, lang), lang)


def _add_derived_ops(text, lang):
    cm = "#" if lang == "py" else "//"
    m, costs = _header(text, cm)
    if not m:
        return text
    ops = set(m.group(1).split())
    sparse = bool(re.search(rf"^{re.escape(cm)}   layout: sparse$", text, re.M))
    wanted = []  # (op names, cost, block maker needing (lang, cost, length), needs)
    if {"cut", "pointGet", "size"} <= ops and "pop" not in ops:
        wanted.append((("pop", "popLeft"), _max_cost(costs["cut"], costs["pointGet"]), "pop", ("cut", "pointGet", "size")))
    if "rangeHash" in ops and "hashAll" not in ops and not sparse:
        wanted.append((("hashAll",), costs["rangeHash"], "hash", ("rangeHash",)))
    if "rangeHashReversed" in ops and "hashAllReversed" not in ops and not sparse:
        wanted.append((("hashAllReversed",), costs["rangeHashReversed"], "hashrev", ("rangeHashReversed",)))
    for op, (name, word) in AGGREGATES.items():
        if op in ops and name not in ops:
            wanted.append(((name,), costs[op], ("agg", op, word), (op,)))
    if "isPalindrome" in ops and "longestPalCenteredAtI" not in ops and not sparse:
        wanted.append((("longestPalCenteredAtI", "longestPalCenteredAtIPlusOne"), _times_log(costs["isPalindrome"]), "pal", ("isPalindrome",)))
    if not wanted:
        return text
    added = set()
    final_cost = {}
    out, last = [], 0
    for s, e in _classes(text, lang):
        cls = text[s:e]
        for names, cost, kind, needs in wanted:
            if not all(_has(cls, lang, x) for x in needs):
                continue
            if sparse and isinstance(kind, tuple):  # only the class over [lo, hi], not a dense helper next to it
                b = _bounds(cls, lang, True)
                if b is None or b[0] != "sparse":
                    continue
                ctor = re.search(r"def __init__\(self, ([^)]*)\)" if lang == "py" else r"^    (?:explicit )?\w+\(([^)]*)\)", cls,
                                 re.M)
                built = bool(ctor and re.search(r"\bvalues\b", ctor.group(1)))
                cls = _insert(cls, lang, _sparse_aggregate_block(lang, kind[1], names[0], kind[2], cost, b[1], b[2], RANGE[built]))
                added.update(names)
                final_cost[names] = cost
                continue
            length = _length(cls, lang)
            if kind == "pop":
                block = _pop_block(lang, cost)
            elif length is None:
                continue
            elif kind == "hash":
                root = _root_hash(cls, lang)
                if root:
                    cost = "1"
                block = _hash_all_block(lang, cost, length, root)
            elif kind == "hashrev":
                root = _root_hash_rev(cls, lang)
                if root:
                    cost = "1"
                block = _hash_all_rev_block(lang, cost, length, root)
            elif isinstance(kind, tuple):  # ("agg", the range op, its word)
                root = _root_aggregate(cls, lang, kind[1])
                if root:
                    cost = "1"
                block = _aggregate_block(lang, kind[1], names[0], kind[2], cost, length, root)
            else:
                block = _pal_block(lang, cost, length)
            cls = _insert(cls, lang, block)
            added.update(names)
            final_cost[names] = cost
        out.append(text[last:s])
        out.append(cls)
        last = e
    out.append(text[last:])
    text = "".join(out)
    if not added:
        return text
    text = text.replace(m.group(0), f"{cm} @operations: {' '.join(sorted(ops | added))}", 1)
    lines = "".join(f"{cm}   {op}: {final_cost.get(names, cost)}\n" for names, cost, _, _ in wanted for op in names if op in added)
    return re.sub(rf"^({re.escape(cm)}   build: )", lambda mm: lines + mm.group(1), text, count=1, flags=re.M)


OLD_PAL = ("longestPalCenteredAt", "longestPalCenteredBetween")


def remove_old_pal(text, lang):
    """text without the first-version longest-palindrome methods (length-returning, old names) and their header lines"""
    cm = "#" if lang == "py" else "//"
    m, _ = _header(text, cm)
    if not m or "longestPalCenteredAt " not in m.group(1) + " ":
        return text
    ops = [o for o in m.group(1).split() if o not in OLD_PAL]
    text = text.replace(m.group(0), f"{cm} @operations: {' '.join(ops)}", 1)
    text = re.sub(rf"^{re.escape(cm)}   (?:longestPalCenteredAt|longestPalCenteredBetween): .*\n", "", text, flags=re.M)
    if lang == "py":
        pat = r"    # O\([^\n]*\) -- length of the longest odd palindrome.*?def longestPalCenteredBetween.*?        return 2 \* lo\n\n?"
    else:
        pat = r"    // O\([^\n]*\) -- length of the longest odd palindrome.*?longestPalCenteredBetween\(long long i\).*?        return 2 \* lo;\n    \}\n\n?"
    text, k = re.subn(pat, "", text, flags=re.S)
    assert k >= 1, "old longest-palindrome block not found"
    return text


def remove_old_hash_all(text, lang):
    """text without the first-version hashAll (the rangeHash wrapper) and its header lines, so it can be re-added"""
    cm = "#" if lang == "py" else "//"
    m, _ = _header(text, cm)
    if not m or " hashAll " not in " " + m.group(1) + " ":
        return text
    if lang == "py":
        pat = r"    # O\([^\n]*\) -- hash of the whole array a\[0\.\.n-1\]: the same base and mod as rangeHash.*?        return self\.rangeHash\(0, [^\n]*\)\n\n?"
    else:
        pat = r"    // O\([^\n]*\) -- hash of the whole array a\[0\.\.n-1\]: the same base and mod as rangeHash.*?        return rangeHash\(0, [^\n]*\);\n    \}\n\n?"
    text, k = re.subn(pat, "", text, flags=re.S)
    if not k:
        return text  # (not the wrapper version: nothing to replace)
    ops = [o for o in m.group(1).split() if o != "hashAll"]
    text = text.replace(m.group(0), f"{cm} @operations: {' '.join(ops)}", 1)
    return re.sub(rf"^{re.escape(cm)}   hashAll: .*\n", "", text, flags=re.M)
