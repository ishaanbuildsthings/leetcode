"""leftmostInValRange / rightmostInValRange / kthInValRange(l, r, [k,] lowVal, highVal): the first / last / k-th index i in
[l, r] with lowVal <= a[i] <= highVal.

Every structure here can already count a value range inside a block of positions, so the k-th index is a walk to the
block where the count reaches k; leftmost is k = 1 and rightmost is k = the whole count. No extra memory.

    python3 val_range_search.py      # adds them to every template in FOLDERS that lacks them; then gen_fast.py,
                                     # format_long_lines.py, and npm run gen:range-queries in site/

gen_dynamic_order.py and sparse_static.py call add_to() on what they write, and gen_msort_updates.py has its own copy of
the idea (its files are built from parts).
"""
import os
import re

DIR = os.environ.get("RANGE_DIR") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "range-queries")
OPS = ("kthInValRange", "leftmostInValRange", "rightmostInValRange")
MERGE_SORT = ["countInValRange-kthGtX-kthGteX-kthInValRange-kthLtX-kthLteX-leftmostInValRange-pointGet-rightmostInValRange",
              "countDistinct-countInValRange-kthGtX-kthGteX-kthInValRange-kthLtX-kthLteX-leftmostInValRange-pointGet-rightmostInValRange"]
BIT_OF_TREES = ["bit-of-trees-order-stats" + s for s in ("", "-sums", "-xor", "-sums-xor")]
SQRT = ["countInValRange-kthInValRange-leftmostInValRange-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeAssign-rangeChmax-rangeChmin-rangeSum-rightmostInValRange"]
FOLDERS = MERGE_SORT + BIT_OF_TREES + SQRT


def method(ext, op, cost, sparse, body, names=("lowVal", "highVal"), integer="int", lr=("l", "r")):
    """One public method with its comment and range check."""
    low, high = names
    l, r = lr
    which = {"kthInValRange": f"the k-th (1-indexed, left to right) i in [{l}, {r}]", "leftmostInValRange": f"the first i in [{l}, {r}]",
             "rightmostInValRange": f"the last i in [{l}, {r}]"}[op]
    rule = f"lo <= {l} <= {r} <= hi" if sparse else f"0 <= {l} <= {r} < n"
    none = "lo - 1" if sparse else "-1"
    k = op == "kthInValRange"
    zeros = {"": "", "updates": "; never-updated indices count as 0", "points": "; indices not given in values count as 0"}[sparse]
    what = f"index of {which} with {low} <= a[i] <= {high}, or {none}{zeros}; needs {rule}, else"
    if ext == "cpp":
        test = f"{l} < lo || {l} > {r} || {r} > hi" if sparse else f"{l} < 0 || {l} > {r} || {r} >= n"
        head = (f"    // O({cost}) -- {what} throws out_of_range\n    {integer} {op}({integer} {l}, {integer} {r}, " + (f"{integer} k, " if k else "") +
                f"T {low}, T {high}) const {{\n        if ({test}) throw out_of_range(\"{op}: needs {rule}\");\n")
        return head + "".join(f"        {x}\n" if x else "\n" for x in body) + "    }\n\n"
    test = f"self.lo <= {l} <= {r} <= self.hi" if sparse else f"0 <= {l} <= {r} < self.n"
    got = f"got {l} = {{{l}}}, {r} = {{{r}}}" + ("" if sparse else ", n = {self.n}")
    head = (f"    # O({cost}) -- {what} IndexError\n    def {op}(self, {l}, {r}, " + ("k, " if k else "") + f"{low}, {high}):\n"
            f"        if not {test}:\n            raise IndexError(f\"{op}: needs {rule}, {got}\")\n")
    return head + "".join(f"        {x}\n" if x else "\n" for x in body) + "\n"


def three(ext, cost, sparse, kth_body, **kw):
    """kthInValRange with the given body, and the two ops that are one call to it."""
    low, high = kw.get("names", ("lowVal", "highVal"))
    l, r = kw.get("lr", ("l", "r"))
    self, end = ("", ";") if ext == "cpp" else ("self.", "")
    return (method(ext, "kthInValRange", cost, sparse, kth_body, **kw) +
            method(ext, "leftmostInValRange", cost, sparse, [f"return {self}kthInValRange({l}, {r}, 1, {low}, {high}){end}"], **kw) +
            method(ext, "rightmostInValRange", cost, sparse,
                   [f"return {self}kthInValRange({l}, {r}, {self}countInValRange({l}, {r}, {low}, {high}), {low}, {high}){end}"], **kw))


# ------------------------------------------------------------------------------------------------ static merge sort tree

MERGE_CPP = """if (valHigh < valLow || k < 1) return -1;
// the same nodes twice: in a node, below.p of its values are < valLow and upTo.p are <= valHigh
Part below[2 * 32 + 4], upTo[2 * 32 + 4];
int m = decompose(ql, qr, lessThan(valLow), below);
decompose(ql, qr, atMost(valHigh), upTo);
for (int i = 0; i < m; i++) {
    auto [d, tl, tr, p] = below[i];
    int q = upTo[i].p;
    if (k > q - p) { k -= q - p; continue; }
    while (tl < tr) {
        int mid = (tl + tr) >> 1, lp = leftCount(d, tl, p), lq = leftCount(d, tl, q);
        if (k <= lq - lp) tr = mid, p = lp, q = lq;
        else k -= lq - lp, tl = mid + 1, p -= lp, q -= lq;
        d++;
    }
    return tl;
}
return -1;""".split("\n")

MERGE_PY = """if valHigh < valLow or k < 1:
    return -1
cnt = self.cnt
# the same nodes twice: in a node, p of its values are < valLow and q are <= valHigh
below = self.decompose(ql, qr, bisect_left(self.sortedVals, valLow))
upTo = self.decompose(ql, qr, bisect_right(self.sortedVals, valHigh))
for (d, tl, tr, p), (_, _, _, q) in zip(below, upTo):
    if k > q - p:
        k -= q - p
        continue
    while tl < tr:
        mid = (tl + tr) >> 1
        row = cnt[d]
        lp = row[tl + p - 1] if p else 0
        lq = row[tl + q - 1] if q else 0
        if k <= lq - lp:
            tr, p, q = mid, lp, lq
        else:
            k -= lq - lp
            tl, p, q = mid + 1, p - lp, q - lq
        d += 1
    return tl
return -1""".split("\n")

MERGE_SPARSE_CPP = """if (valHigh < valLow) return lo - 1;
return kthWithZeros(l, r, k, valLow <= T(0) && T(0) <= valHigh,
    [&](int i0, int t) -> long long { return t > i0 ? inner.countInValRange(i0, t - 1, valLow, valHigh) : 0; },
                    [&](int a, int b, int kk) { return inner.kthInValRange(a, b, kk, valLow, valHigh); });""".split("\n")

MERGE_SPARSE_PY = """if valHigh < valLow:
    return self.lo - 1
i0 = bisect_left(self.idx, l)
return self._kth(l, r, k, valLow <= 0 <= valHigh,
                 lambda t: self.inner.countInValRange(i0, t - 1, valLow, valHigh) if t > i0 else 0,
                 lambda a, b, kk: self.inner.kthInValRange(a, b, kk, valLow, valHigh))""".split("\n")

# ------------------------------------------------------------------------------------------------ BIT of value trees

BIT_CPP = """if (highVal < lowVal || k < 1) return -1;
if (l) k += countInValRange(0, l - 1, lowVal, highVal);  // now the k-th of the whole array
long long i = 0, step = 1;
while (step * 2 <= n) step *= 2;
for (; step; step >>= 1) {  // walk down the BIT: a[0..i-1] always has fewer than k of them
    if (i + step > n) continue;
    long long c = treeBelow(root[i + step], ub(highVal)) - treeBelow(root[i + step], lb(lowVal));
    if (c < k) k -= c, i += step;
}
return i <= r ? i : -1;""".split("\n")

BIT_PY = """if highVal < lowVal or k < 1:
    return -1
if l:
    k += self.countInValRange(0, l - 1, lowVal, highVal)  # now the k-th of the whole array
root, i, step = self.root, 0, 1 << self.n.bit_length() >> 1
while step:  # walk down the BIT: a[0..i-1] always has fewer than k of them
    if i + step <= self.n:
        c = self._treeBelow(root[i + step], highVal + 1) - self._treeBelow(root[i + step], lowVal)
        if c < k:
            k -= c
            i += step
    step >>= 1
return i if i <= r else -1""".split("\n")

BIT_SPARSE_CPP = """if (highVal < lowVal || k < 1) return lo - 1;
if (l > lo) k += countInValRange(lo, l - 1, lowVal, highVal);  // now the k-th of the whole array
bool zeroOk = lowVal <= T(0) && T(0) <= highVal;
long long i = 0, size = hi - lo + 1, step = 1;
while (step <= size / 2) step *= 2;
for (; step; step >>= 1) {  // walk down the BIT: the first i indices always have fewer than k of them
    if (step > size - i) continue;
    auto it = root.find(i + step);
    int t = it == root.end() ? 0 : it->second;
    long long c = treeBelow(t, ub(highVal)) - treeBelow(t, lb(lowVal));
    if (zeroOk) c += step - nd[t].C;  // this BIT node covers step indices; the ones not stored are 0
    if (c < k) k -= c, i += step;
}
return i <= r - lo ? lo + i : lo - 1;""".split("\n")

BIT_SPARSE_PY = """if highVal < lowVal or k < 1:
    return self.lo - 1
if l > self.lo:
    k += self.countInValRange(self.lo, l - 1, lowVal, highVal)  # now the k-th of the whole array
zeroOk = lowVal <= 0 <= highVal
size = self.hi - self.lo + 1
i, step = 0, 1 << size.bit_length() >> 1
while step:  # walk down the BIT: the first i indices always have fewer than k of them
    if i + step <= size:
        t = self.root.get((i + step) ^ SALT, 0)
        c = self._treeBelow(t, highVal + 1) - self._treeBelow(t, lowVal)
        if zeroOk:
            c += step - self.C[t]  # this BIT node covers step indices; the ones not stored are 0
        if c < k:
            k -= c
            i += step
    step >>= 1
return self.lo + i if i <= r - self.lo else self.lo - 1""".split("\n")

TREE_BELOW_CPP = """    // # of values < x in one value tree
    long long treeBelow(int t, long long x) const {
        if (x <= vlo) return 0;
        if (x > vhi) return nd[t].C;
        long long nl = vlo, nh = vhi, cnt = 0;
        while (t && nl != nh) {
            long long mid = nl + (nh - nl) / 2;
            if (x <= mid) t = nd[t].L, nh = mid;
            else cnt += nd[nd[t].L].C, t = nd[t].R, nl = mid + 1;
        }
        return cnt;
    }

"""

TREE_BELOW_PY = """    # # of values < x in one value tree
    def _treeBelow(self, t, x):
        L, R, C = self.L, self.R, self.C
        if x <= self.vlo:
            return 0
        if x > self.vhi:
            return C[t]
        nl, nh, cnt = self.vlo, self.vhi, 0
        while t and nl != nh:
            mid = (nl + nh) >> 1
            if x <= mid:
                t, nh = L[t], mid
            else:
                cnt += C[L[t]]
                t, nl = R[t], mid + 1
        return cnt

"""

# ------------------------------------------------------------------------------------------------ sqrt blocks

SQRT_CPP = """if (high < low || k < 1) return -1;
for (int b = l / B, br = r / B; b <= br; b++) {
    int from = max(l, lo(b)), to = min(r, hi(b));
    if (from == lo(b) && to == hi(b)) {  // a whole block: skip it if the k-th one is further right
        int c = countInValRange(from, to, low, high);
        if (k > c) { k -= c; continue; }
    }
    for (int i = from; i <= to; i++) {
        T v = applyTag(b, vals[i]);
        if (low <= v && v <= high && --k == 0) return i;
    }
}
return -1;""".split("\n")

SQRT_PY = """if high < low or k < 1:
    return -1
B = self.blockSize
for b in range(l // B, r // B + 1):
    start, end = b * B, min(b * B + B, self.n) - 1
    if l <= start and end <= r:  # a whole block: skip it if the k-th one is further right
        c = COUNT
        if k > c:
            k -= c
            continue
    for i in range(max(l, start), min(r, end) + 1):
        if low <= self.pointGet(i) <= high:
            k -= 1
            if not k:
                return i
return -1"""

# (the readable class counts a lone block slot by slot, so its whole-block count becomes a helper that both ops use)
CLEAN_OLD = "            add, chmin, chmax = self.lazyAdd[b], self.lazyChmin[b], self.lazyChmax[b]\n            srt = self.sortedBeforeTags[b]\n"


def insert_before(text, anchor, new, start=0):
    i = text.index(anchor, start)
    return text[:i] + new + text[i:]


def add_header(text, ext, cost):
    cm = "//" if ext == "cpp" else "#"

    def ops(m):
        return m[1] + " ".join(sorted(m[2].split() + list(OPS)))
    text = re.sub(rf"^({cm} @operations: )(.*)$", ops, text, count=1, flags=re.M)
    head, sep, rest = text.partition(f"{cm} @complexities:\n")
    lines, after = [], rest.split("\n")
    while after[0].startswith(f"{cm}   "):
        lines.append(after.pop(0))
    derived = [x for x in lines if re.match(rf"{cm}   (minAll|maxAll|sumAll|build):", x)]  # (kept last, as the files have them)
    lines = sorted([x for x in lines if x not in derived] + [f"{cm}   {op}: {cost}" for op in OPS])
    return head + sep + "\n".join(lines + derived + after)


def add_to_text(text, folder, stem, ext):
    """text with the three ops added (unchanged if it has them)."""
    cm, sparse = "//" if ext == "cpp" else "#", stem == "sparse"
    cpp = ext == "cpp"
    if "leftmostInValRange" in re.search(r"@operations: (.*)", text)[1].split():  # (the folder name in the link has it too)
        return text
    if folder in MERGE_SORT:
        args = {"names": ("valLow", "valHigh")}
        if " kthInValRange(" not in text:  # (a sparse file that embeds a template that has them already: only its wrapper)
            text = insert_before(text, f"    {cm} O(1) -- a[i]; needs 0 <= i < n",
                                 three(ext, "logN", "", MERGE_CPP if cpp else MERGE_PY, lr=("ql", "qr"), **args))
        if sparse:
            text = insert_before(text, f"    {cm} O(logN) -- a[i]; 0 if not given", three(
                ext, "log^2 N", "points", MERGE_SPARSE_CPP if cpp else MERGE_SPARSE_PY, integer="long long", **args))
        return add_header(text, ext, "log^2(N)" if sparse else "log(N)")
    if folder in BIT_OF_TREES:
        cost, label = ("logU * logU", "log(U)*log(U)") if sparse else ("logN * logU", "log(N)*log(U)")
        body = (BIT_SPARSE_CPP if cpp else BIT_SPARSE_PY) if sparse else BIT_CPP if cpp else BIT_PY
        mark = f"    {cm} ---- internals ----\n"
        text = insert_before(text, mark, three(ext, cost, "updates" if sparse else "", body, integer="long long"))
        walks = text.index("\n\n", text.index("internals: walks over the value trees")) + 2
        text = text[:walks] + (TREE_BELOW_CPP if cpp else TREE_BELOW_PY) + text[walks:]
        return add_header(text, ext, label)
    assert folder in SQRT, folder
    names = {"names": ("low", "high")}
    if cpp:
        text = insert_before(text, "    // O(sqrt N log N) -- a[l] + ... + a[r]", three(ext, "sqrt N log N", "", SQRT_CPP, **names))
    else:
        clean = text.index("class SqrtBlocks_CLEAN_CODE")
        fast, slow = text[:clean], text[clean:]
        body = SQRT_PY.replace("COUNT", "self.countInValRange(start, end, low, high)").split("\n")
        fast = insert_before(fast, "    # O(root N log N) -- sum of l...r", three(ext, "root N log N", "", body, **names))
        # the readable class: lift the whole-block count out of its loop
        i = slow.index(CLEAN_OLD)
        j = slow.index("\n        return res\n", i)
        block = slow[i:j].rstrip("\n").replace("\n    ", "\n")[4:].replace("res += ", "res += ")
        slow = slow[:i] + "            res += self._countInBlock(b, low, high)\n" + slow[j:]
        helper = ("    # O(logN) -- how many values of the whole block b are in low...high\n"
                  "    def _countInBlock(self, b, low, high):\n        res = 0\n" + block + "\n        return res\n\n")
        body = SQRT_PY.replace("COUNT", "self._countInBlock(b, low, high)").split("\n")
        slow = insert_before(slow, "    # O(Root(N) * logN) gets sum of l...r", helper + three(ext, "Root(N) * logN", "", body, **names))
        text = fast + slow
    return add_header(text, ext, "sqrt(N)*log(N)")


def add_to(path):
    """Adds the ops to one template / sparse file on disk."""
    folder, (stem, ext) = os.path.basename(os.path.dirname(path)), os.path.basename(path).split(".")
    text = open(path).read()
    new = add_to_text(text, folder, stem, ext)
    if new != text:
        open(path, "w").write(new)
    return new != text


def main():
    changed = 0
    for folder in FOLDERS:
        for name in ("template.py", "template.cpp", "sparse.py", "sparse.cpp"):
            path = os.path.join(DIR, folder, name)
            if os.path.exists(path):
                changed += add_to(path)
    print(f"{changed} files changed in {len(FOLDERS)} folders")


if __name__ == "__main__":
    main()
