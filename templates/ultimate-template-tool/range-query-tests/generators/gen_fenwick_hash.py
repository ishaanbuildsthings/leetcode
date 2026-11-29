"""Fenwick trees of position-weighted hashes: point updates and range hashes in O(log N) with one flat array per hash
direction, O(1) pointGet / hashAll, and optionally push / pop at both ends over an oversized array.

    python3 gen_fenwick_hash.py      # then gen_fast.py, format_long_lines.py, then npm run gen:range-queries in site/

  BIT-hash                     forward hashes: rangeHash, rangesEqual (and, derived, longestCommonPrefix and
                               isLexicographicallyGreater)
  BIT-hash-palindrome          forward and reversed hashes: also rangeHashReversed, isPalindrome (and, derived, the
                               longest palindrome walks)
  BIT-hash-deque               BIT-hash, plus append / appendLeft / pop / popLeft: the window sits mid-array in a
                               tree twice its size, rebuilt (O(N), amortized away) when an end runs out of room
  BIT-hash-palindrome-deque    both

A value v hashes as code(v) + an offset drawn at random once per run (not + 1: pointAdd can make any value, and the
one that hashes as 0 would vanish from the front of a range), and a[l..r] read left to right is
sum (code(a[k]) + offset) * base^(r - k). The base is the rolling hash templates' shared random one.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from note_lang import write_template  # noqa: E402

DIR = os.environ.get("RANGE_DIR") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "range-queries")
URL = "https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries"

VARIANTS = [("BIT-hash", False, False), ("BIT-hash-palindrome", True, False), ("BIT-hash-deque", False, True),
            ("BIT-hash-palindrome-deque", True, True)]


def costs(rev, deque):
    c = {"getAll": "N", "hashAll": "1", "pointAdd": "log(N)", "pointAssign": "log(N)", "pointChmax": "log(N)",
         "pointChmin": "log(N)", "pointGet": "1", "rangeHash": "log(N)", "rangesEqual": "log(N)", "size": "1"}
    if rev:
        c.update({"hashAllReversed": "1", "isPalindrome": "log(N)", "rangeHashReversed": "log(N)"})
    if deque:
        c.update({"append": "log(N) amortized", "appendLeft": "log(N) amortized", "pop": "log(N)", "popLeft": "log(N)"})
    return c


def memory(rev, deque):
    k = 2 if deque else 1
    node = f"vals[{k}*N] F[{k}*N]" + (f" G[{k}*N]" if rev else "")
    note = ("a Fenwick tree of (code(a[k]) + offset) * base^-k gives a[l..r]'s hash as a prefix difference times base^r"
            + ("; a second one of (code(a[k]) + offset) * base^k gives the reversed hash" if rev else "")
            + "; running totals keep hashAll O(1)")
    if deque:
        note += ("; the window sits mid-array in a tree up to twice the most it has held (+16), rebuilt around the middle "
                 "in O(N) when an append finds its end full, so pushes are O(log N) amortized")
    return {"layout": "none", "node": node, "tags": "none", "other": "none", "note": note}


def header(cm, rev, deque):
    c = costs(rev, deque)
    ops = sorted(c)
    lines = [f"@operations: {' '.join(ops)}", "@data-structure-type: BIT", "@letters: same", "@complexities:"]
    lines += [f"  {op}: {c[op]}" for op in ops] + ["  build: N", "@memory:"]
    m = memory(rev, deque)
    lines += [f"  {k}: {m[k]}" for k in ("layout", "node", "tags", "other", "note")]
    return "\n".join(f"{cm} {x}" for x in lines) + "\n"


def about(rev, deque):
    what = "forward and reversed hashes" if rev else "hashes"
    lines = [
        f"Range {what} with point updates, on Fenwick trees: each position holds its value times a power of the base, so",
        "a range's hash is a prefix difference scaled by one power (O(log N)); pointGet and hashAll are O(1)."
        + (" The window" if deque else ""),
    ]
    if deque:
        lines += ["also grows and shrinks at both ends: it sits mid-array, rebuilt around the middle when an end runs out",
                  "of room (amortized away)."]
    lines += [
        "Values are numbers or single characters (then they hash by their code). All indices 0-based, ranges inclusive.",
        "Hashes: polynomial, mod a prime (2^61 - 1 unless you pass one), with a base and a value offset drawn at random once",
        "per run and shared by every FenwickHash in it, so their hashes compare; a base and mod passed to the constructor",
        "are that structure's own.",
    ]
    return lines


def usage(rows, cm):
    width = max(len(code) for code, _ in rows) + 2
    return f"{cm}\n{cm} Usage:\n" + "".join(f"{cm}     {code.ljust(width)}{cm} {note}\n" if note else f"{cm}     {code}\n" for code, note in rows)


def py_usage(rev, deque):
    rows = [("arr = [3, 1, 4, 1, 5]", ""),
            ("t1 = FenwickHash(arr)", "the defaults: negatives, large numbers, chars, the run's random base")]
    if deque:
        rows.append(("t0 = FenwickHash()", "or start empty"))
    rows += [("t2 = FenwickHash(arr, hashBase=base)", "your base, mod 2^61 - 1"),
             ("t3 = FenwickHash(arr, hashMod=mod)", "the run's random base, your mod"),
             ("t4 = FenwickHash(arr, hashBase=base, hashMod=mod)", "both"),
             ('s = FenwickHash("abacaba")', "a string works too (values are its characters)"),
             ("t1.pointAssign(2, 1)", "a = [3, 1, 1, 1, 5]"),
             ("t1.rangesEqual(1, 2, 2, 3)", "True: [1, 1] == [1, 1]")]
    if rev:
        rows.append(("s.isPalindrome(0, 6)", 'True: "abacaba"'))
    if deque:
        rows += [("t1.appendLeft(9)", "a = [9, 3, 1, 1, 1, 5]"), ("t1.pop()", "5; a = [9, 3, 1, 1, 1]")]
    return rows


def cpp_usage(rev, deque):
    rows = [("vector<long long> arr = {3, 1, 4, 1, 5};", ""),
            ("unsigned long long base = 911, mod = 1000000007;", "set these only to match something else"),
            ("FenwickHash<long long> t1(arr);", "the defaults: negatives, large numbers, chars, the run's random base")]
    if deque:
        rows.append(("FenwickHash<long long> t0;", "or start empty"))
    rows += [("FenwickHash<long long> t2(arr, base);", "your base, mod 2^61 - 1"),
             ("FenwickHash<long long> t3(arr, nullopt, mod);", "the run's random base, your mod"),
             ("FenwickHash<long long> t4(arr, base, mod);", "both"),
             ("FenwickHash<char> s(vector<char>(str.begin(), str.end()));", "characters: T = char"),
             ("t1.pointAssign(2, 1);", "a = {3, 1, 1, 1, 5}"),
             ("t1.rangesEqual(1, 2, 2, 3);", "true: {1, 1} == {1, 1}")]
    if rev:
        rows.append(("s.isPalindrome(0, 6);", 'true when str = "abacaba"'))
    if deque:
        rows += [("t1.appendLeft(9);", "a = {9, 3, 1, 1, 1, 5}"), ("t1.pop();", "5; a = {9, 3, 1, 1, 1}")]
    return rows


def py_class(rev, deque):
    out = f'''import random


_HP = (1 << 61) - 1  # the default mod: a prime
# the run's random base, drawn once when the program starts: no test can be built against it, and every structure in the
# run hashes with it, so their hashes compare (two of these templates pasted into one file share this one variable)
_HB = random.randrange(1 << 40, _HP - 1)
# the run's random value offset: a value v hashes as v + _HO, so no value an update can make reliably hashes as 0 (a 0
# in front of a range would vanish)
_HO = random.randrange(1, _HP)


class FenwickHash:
    # O(N) -- arr: the initial array (a list of ints, negatives included, or a string / list of single characters){", or" if deque else ""}
    # {"left out to start empty. " if deque else ""}Hashing just works with the defaults: any values, negatives and characters, with the run's
    # random base (shared by every structure of the run, so their hashes compare) and the prime mod 2^61 - 1. Set
    # hashBase / hashMod only to match something else: then the mod must be a prime and the base in [2, mod - 2]
    def __init__(self, arr{"=()" if deque else ""}, hashBase=None, hashMod=None):
        self.mod = _HP if hashMod is None else hashMod
        self.base = (_HB if hashBase is None else hashBase) % self.mod
        self.inv = pow(self.base, self.mod - 2, self.mod)
        self._code = self._firstCode  # (characters hash by their code, numbers as they are: the first value decides)
        vals = list(arr)
        {"cap = 2 * len(vals) + 16" if deque else "cap = len(vals)"}
        self._build(vals, cap, {"(cap - len(vals)) // 2" if deque else "0"})

    # O(1) -- the {"current " if deque else ""}length of the array
    def size(self):
        return self.n

    # O(N) -- the whole array as a list
    def getAll(self):
        return self.vals[self.off:self.off + self.n]

    # O(1) -- a[i]
    def pointGet(self, i):
        return self.vals[self.off + i]

    # O(log N) -- a[i] = v
    def pointAssign(self, i, v):
        self._set(self.off + i, v)

    # O(log N) -- a[i] += v
    def pointAdd(self, i, v):
        p = self.off + i
        self._set(p, self.vals[p] + v)

    # O(log N) -- a[i] = max(a[i], v)
    def pointChmax(self, i, v):
        p = self.off + i
        if v > self.vals[p]:
            self._set(p, v)

    # O(log N) -- a[i] = min(a[i], v)
    def pointChmin(self, i, v):
        p = self.off + i
        if v < self.vals[p]:
            self._set(p, v)

    # O(log N) -- hash of a[l..r] read left to right (mod 2^61 - 1, random base): equal ranges hash equal
    def rangeHash(self, l, r):
        pl, pr = self.off + l, self.off + r
        return (self._pre(self.F, pr + 1) - self._pre(self.F, pl)) * pow(self.base, pr, self.mod) % self.mod

    # O(log N) -- are a[l1..r1] and a[l2..r2] equal (by hash)
    def rangesEqual(self, l1, r1, l2, r2):
        return r1 - l1 == r2 - l2 and self.rangeHash(l1, r1) == self.rangeHash(l2, r2)

    # O(1) -- hash of the whole array (rangeHash(0, n - 1); 0 when empty)
    def hashAll(self):
        return self.totF * self.bEnd % self.mod * self.inv % self.mod
'''
    if rev:
        out += '''
    # O(log N) -- hash of a[l..r] read right to left: rangeHashReversed(l, r) == rangeHash of the reversed values
    def rangeHashReversed(self, l, r):
        pl, pr = self.off + l, self.off + r
        return (self._pre(self.G, pr + 1) - self._pre(self.G, pl)) * pow(self.inv, pl, self.mod) % self.mod

    # O(1) -- hash of the whole array read right to left (0 when empty)
    def hashAllReversed(self):
        return self.totG * self.invOff % self.mod

    # O(log N) -- is a[l..r] a palindrome (its two hashes agree)
    def isPalindrome(self, l, r):
        return self.rangeHash(l, r) == self.rangeHashReversed(l, r)
'''
    if deque:
        out += f'''
    # O(log N) amortized -- append v at the right end
    def append(self, v):
        if self.off + self.n == self.cap:
            self._recenter()
        self._set(self.off + self.n, v)
        self.n += 1
        self.bEnd = self.bEnd * self.base % self.mod

    # O(log N) amortized -- insert v at the left end (it becomes a[0]; every index shifts up by 1)
    def appendLeft(self, v):
        if self.off == 0:
            self._recenter()
        self.off -= 1
        self.n += 1
        self.invOff = self.invOff * self.base % self.mod
        self._set(self.off, v)

    # O(log N) -- remove the last value and return it; needs size() >= 1, else raises IndexError
    def pop(self):
        if self.n < 1:
            raise IndexError("pop: needs size() >= 1")
        p = self.off + self.n - 1
        v = self.vals[p]
        self._clear(p)
        self.n -= 1
        self.bEnd = self.bEnd * self.inv % self.mod
        return v

    # O(log N) -- remove a[0] and return it (every index shifts down by 1); needs size() >= 1, else raises IndexError
    def popLeft(self):
        if self.n < 1:
            raise IndexError("popLeft: needs size() >= 1")
        p = self.off
        v = self.vals[p]
        self._clear(p)
        self.off += 1
        self.n -= 1
        self.invOff = self.invOff * self.inv % self.mod
        return v
'''
    out += f'''
    # ---- internals ----

    def _build(self, vals, cap, off):  # vals at positions off.., in a tree of cap slots, O(cap)
        mod, base, inv = self.mod, self.base, self.inv
        n = self.n = len(vals)
        self.cap, self.off = cap, off
        self.vals = [None] * off + vals + [None] * (cap - off - n)
        F = self.F = [0] * (cap + 1)  # F: Fenwick over (code(a[k]) + offset) * base^-p, p = k's slot
        {"G = self.G = [0] * (cap + 1)  # G: Fenwick over (code(a[k]) + offset) * base^p" if rev else ""}
        wi = pow(inv, off, mod)
        {"wb = pow(base, off, mod)" if rev else ""}
        totF{" = totG" if rev else ""} = 0
        for k, v in enumerate(vals):
            c = (self._code(v) + _HO) % mod
            F[off + k + 1] = x = c * wi % mod
            totF += x
            wi = wi * inv % mod
            {"G[off + k + 1] = x = c * wb % mod" if rev else ""}
            {"totG += x" if rev else ""}
            {"wb = wb * base % mod" if rev else ""}
        for i in range(1, cap + 1):  # (the linear Fenwick build: each node hands its sum to its parent)
            j = i + (i & -i)
            if j <= cap:
                F[j] = (F[j] + F[i]) % mod
                {"G[j] = (G[j] + G[i]) % mod" if rev else ""}
        self.totF = totF % mod
        {"self.totG = totG % mod" if rev else ""}
        self.bEnd = pow(base, off + n, mod)  # base^(one past the last slot): hashAll's scale, times base^-1
        self.invOff = pow(inv, off, mod)  # base^-(the first slot): hashAllReversed's scale
'''
    if deque:
        out += '''
    def _recenter(self):  # an end is full: the window, mid-array in a tree twice its size (+16), O(N)
        vals = self.getAll()
        cap = 2 * len(vals) + 16
        self._build(vals, cap, (cap - len(vals)) // 2)

    def _clear(self, p):  # slot p back to empty (it hashes as nothing)
        self._addAt(p, -((self._code(self.vals[p]) + _HO) % self.mod))
        self.vals[p] = None
'''
    out += f'''
    def _set(self, p, v):  # slot p holds v
        old = self.vals[p]
        d = (self._code(v) + _HO) % self.mod - (0 if old is None else (self._code(old) + _HO) % self.mod)
        self.vals[p] = v
        if d:
            self._addAt(p, d)

    def _addAt(self, p, d):  # slot p's code + offset goes up by d
        mod = self.mod
        x = d * pow(self.inv, p, mod) % mod
        self.totF = (self.totF + x) % mod
        {"y = d * pow(self.base, p, mod) % mod" if rev else ""}
        {"self.totG = (self.totG + y) % mod" if rev else ""}
        F{", G" if rev else ""} = self.F{", self.G" if rev else ""}
        i, cap = p + 1, self.cap
        while i <= cap:
            F[i] = (F[i] + x) % mod
            {"G[i] = (G[i] + y) % mod" if rev else ""}
            i += i & -i

    def _pre(self, T, i):  # sum of the first i slots
        s = 0
        while i:
            s += T[i]
            i &= i - 1
        return s % self.mod

    def _firstCode(self, v):  # the first value decides how values hash (so starting empty works): characters by code
        self._code = ord if isinstance(v, str) else int
        return self._code(v)
'''
    return "\n".join(line for line in out.split("\n") if line.strip() or line == "")


def cpp_class(rev, deque):
    out = f'''// The run's random base, shared by every rolling-hash structure built without one (so their hashes compare): no test
// can be built against it. Two rolling-hash templates in one file share this one copy.
#ifndef LEETGOAT_ROLLING_HASH_SHARED
#define LEETGOAT_ROLLING_HASH_SHARED
struct RollingHashShared {{
    static constexpr unsigned long long HP = (1ULL << 61) - 1;  // the default mod: a prime
    static inline unsigned long long base = 0;
    static unsigned long long rnd() {{
        static mt19937_64 g(chrono::steady_clock::now().time_since_epoch().count());
        return g();
    }}
    static void init() {{  // (the random base, the first time anything is built)
        if (!base) base = (1ULL << 40) + rnd() % (HP - (1ULL << 41));
    }}
}};
#endif
// The run's random value offset: a value v hashes as v + offset, so no value an update can make reliably hashes as 0
// (a 0 in front of a range would vanish).
#ifndef LEETGOAT_FENWICK_HASH_SHARED
#define LEETGOAT_FENWICK_HASH_SHARED
struct FenwickHashShared {{
    static inline unsigned long long offset = 0;
    static void init() {{
        if (!offset) offset = 1 + RollingHashShared::rnd() % (RollingHashShared::HP - 1);
    }}
}};
#endif

template <typename T>
struct FenwickHash {{
    using U64 = unsigned long long;
    using R = RollingHashShared;
    int n = 0, cap = 0, off = 0;
    vector<T> vals;  // vals[p]: the value in slot p (the window is slots off .. off + n - 1)
    vector<char> used;  // (is slot p in the window: an empty slot hashes as nothing)
    vector<U64> F;  // Fenwick over (code(a[k]) + offset) * base^-p, p = k's slot (1-indexed inside)
{"    vector<U64> G;  // Fenwick over (code(a[k]) + offset) * base^p" if rev else ""}
    U64 mod, base, baseInv, totF = 0{", totG = 0" if rev else ""}, bEnd = 1, invOff = 1;

    // O(N) -- arr: the initial array (a vector of ints, long longs or chars; negatives are fine){", or left out to start" if deque else ""}
    // {"empty. " if deque else ""}Hashing just works with the defaults: any 64-bit values, negatives and characters, with the run's random
    // base (shared by every structure of the run, so their hashes compare) and the prime mod 2^61 - 1 (the fast one:
    // its reduction is two shifts). Set hashBase / hashMod only to match something else: then the mod must be a prime
    // below 2^63 and the base in [2, mod - 2]
    explicit FenwickHash(const vector<T>& arr{" = {}" if deque else ""}, optional<U64> hashBase = nullopt, optional<U64> hashMod = nullopt) {{
        R::init();
        FenwickHashShared::init();
        mod = hashMod ? *hashMod : R::HP;
        base = (hashBase ? *hashBase : R::base) % mod;
        baseInv = power(base, mod - 2);
        int cap0 = {"2 * (int)arr.size() + 16" if deque else "(int)arr.size()"};
        build(arr, cap0, {"(cap0 - (int)arr.size()) / 2" if deque else "0"});
    }}

    // O(1) -- the {"current " if deque else ""}length of the array
    int size() const {{ return n; }}

    // O(N) -- the whole array
    vector<T> getAll() const {{ return vector<T>(vals.begin() + off, vals.begin() + off + n); }}

    // O(1) -- a[i]
    T pointGet(int i) const {{
        return vals[off + i];
    }}

    // O(log N) -- a[i] = v
    void pointAssign(int i, T v) {{
        setSlot(off + i, v);
    }}

    // O(log N) -- a[i] += v
    void pointAdd(int i, T v) {{
        setSlot(off + i, vals[off + i] + v);
    }}

    // O(log N) -- a[i] = max(a[i], v)
    void pointChmax(int i, T v) {{
        if (v > vals[off + i]) setSlot(off + i, v);
    }}

    // O(log N) -- a[i] = min(a[i], v)
    void pointChmin(int i, T v) {{
        if (v < vals[off + i]) setSlot(off + i, v);
    }}

    // O(log N) -- hash of a[l..r] read left to right (mod 2^61 - 1, random base): equal ranges hash equal
    U64 rangeHash(int l, int r) const {{
        int pl = off + l, pr = off + r;
        return mul(sub(pre(F, pr + 1), pre(F, pl)), power(base, pr));
    }}

    // O(log N) -- are a[l1..r1] and a[l2..r2] equal (by hash)
    bool rangesEqual(int l1, int r1, int l2, int r2) const {{
        return r1 - l1 == r2 - l2 && rangeHash(l1, r1) == rangeHash(l2, r2);
    }}

    // O(1) -- hash of the whole array (rangeHash(0, n - 1); 0 when empty)
    U64 hashAll() const {{ return mul(mul(totF, bEnd), baseInv); }}
'''
    if rev:
        out += '''
    // O(log N) -- hash of a[l..r] read right to left: rangeHashReversed(l, r) == rangeHash of the reversed values
    U64 rangeHashReversed(int l, int r) const {
        int pl = off + l, pr = off + r;
        return mul(sub(pre(G, pr + 1), pre(G, pl)), power(baseInv, pl));
    }

    // O(1) -- hash of the whole array read right to left (0 when empty)
    U64 hashAllReversed() const { return mul(totG, invOff); }

    // O(log N) -- is a[l..r] a palindrome (its two hashes agree)
    bool isPalindrome(int l, int r) const {
        return rangeHash(l, r) == rangeHashReversed(l, r);
    }
'''
    if deque:
        out += '''
    // O(log N) amortized -- append v at the right end
    void append(T v) {
        if (off + n == cap) recenter();
        setSlot(off + n, v);
        n++;
        bEnd = mul(bEnd, base);
    }

    // O(log N) amortized -- insert v at the left end (it becomes a[0]; every index shifts up by 1)
    void appendLeft(T v) {
        if (off == 0) recenter();
        off--;
        n++;
        invOff = mul(invOff, base);
        setSlot(off, v);
    }

    // O(log N) -- remove the last value and return it; needs size() >= 1, else throws out_of_range
    T pop() {
        if (n < 1) throw out_of_range("pop: needs size() >= 1");
        int p = off + n - 1;
        T v = vals[p];
        clearSlot(p);
        n--;
        bEnd = mul(bEnd, baseInv);
        return v;
    }

    // O(log N) -- remove a[0] and return it (every index shifts down by 1); needs size() >= 1, else throws out_of_range
    T popLeft() {
        if (n < 1) throw out_of_range("popLeft: needs size() >= 1");
        int p = off;
        T v = vals[p];
        clearSlot(p);
        off++;
        n--;
        invOff = mul(invOff, baseInv);
        return v;
    }
'''
    out += f'''
    // ---- internals ----

    void build(const vector<T>& arr, int cap0, int off0) {{  // arr at slots off0.., in a tree of cap0 slots, O(cap0)
        n = (int)arr.size();
        cap = cap0;
        off = off0;
        vals.assign(cap, T());
        used.assign(cap, 0);
        F.assign(cap + 1, 0);
{"        G.assign(cap + 1, 0);" if rev else ""}
        totF = 0;
{"        totG = 0;" if rev else ""}
        U64 wi = power(baseInv, off){", wb = power(base, off)" if rev else ""};
        for (int k = 0; k < n; k++) {{
            vals[off + k] = arr[k];
            used[off + k] = 1;
            U64 c = hval(arr[k]);
            F[off + k + 1] = mul(c, wi);
            totF = add(totF, F[off + k + 1]);
            wi = mul(wi, baseInv);
{"            G[off + k + 1] = mul(c, wb);" if rev else ""}
{"            totG = add(totG, G[off + k + 1]);" if rev else ""}
{"            wb = mul(wb, base);" if rev else ""}
        }}
        for (int i = 1; i <= cap; i++) {{  // (the linear Fenwick build: each node hands its sum to its parent)
            int j = i + (i & -i);
            if (j <= cap) {{
                F[j] = add(F[j], F[i]);
{"                G[j] = add(G[j], G[i]);" if rev else ""}
            }}
        }}
        bEnd = power(base, off + n);  // base^(one past the last slot): hashAll's scale, times base^-1
        invOff = power(baseInv, off);  // base^-(the first slot): hashAllReversed's scale
    }}
'''
    if deque:
        out += '''
    void recenter() {  // an end is full: the window, mid-array in a tree twice its size (+16), O(N)
        vector<T> cur = getAll();
        int cap0 = 2 * (int)cur.size() + 16;
        build(cur, cap0, (cap0 - (int)cur.size()) / 2);
    }

    void clearSlot(int p) {  // slot p back to empty (it hashes as nothing)
        addAt(p, mod - hval(vals[p]));
        used[p] = 0;
        vals[p] = T();
    }
'''
    out += f'''
    void setSlot(int p, T v) {{  // slot p holds v
        U64 d = sub(hval(v), used[p] ? hval(vals[p]) : 0);
        vals[p] = v;
        used[p] = 1;
        if (d) addAt(p, d);
    }}

    void addAt(int p, U64 d) {{  // slot p's code + offset goes up by d
        U64 x = mul(d, power(baseInv, p));
        totF = add(totF, x);
{"        U64 y = mul(d, power(base, p));" if rev else ""}
{"        totG = add(totG, y);" if rev else ""}
        for (int i = p + 1; i <= cap; i += i & -i) {{
            F[i] = add(F[i], x);
{"            G[i] = add(G[i], y);" if rev else ""}
        }}
    }}

    U64 pre(const vector<U64>& tree, int i) const {{  // sum of the first i slots
        U64 s = 0;
        for (; i > 0; i &= i - 1) s = add(s, tree[i]);
        return s;
    }}

    U64 hval(T v) const {{  // a value's code + the run's offset, mod mod (characters by their code, negatives wrapped)
        long long x = (long long)v % (long long)mod;
        if (x < 0) x += (long long)mod;
        return add((U64)x, FenwickHashShared::offset % mod);
    }}

    U64 add(U64 a, U64 b) const {{
        a += b;
        return a >= mod ? a - mod : a;
    }}

    U64 sub(U64 a, U64 b) const {{ return a >= b ? a - b : a + mod - b; }}

    U64 mul(U64 a, U64 b) const {{
        unsigned __int128 x = (unsigned __int128)a * b;
        if (mod == R::HP) {{  // (2^61 - 1: two shifts instead of a division)
            U64 y = (U64)(x & R::HP) + (U64)(x >> 61);
            y = (y & R::HP) + (y >> 61);
            return y >= R::HP ? y - R::HP : y;
        }}
        return (U64)(x % mod);
    }}

    U64 power(U64 b, long long e) const {{
        U64 r = 1;
        for (b %= mod; e > 0; e >>= 1, b = mul(b, b))
            if (e & 1) r = mul(r, b);
        return r;
    }}
}};
'''
    return "\n".join(line for line in out.split("\n") if line.strip() or line == "")


def main():
    for folder, rev, deque in VARIANTS:
        path = os.path.join(DIR, folder)
        os.makedirs(path, exist_ok=True)
        top = lambda c, name: f"{c} Template by https://github.com/ishaanbuildsthings\n{c} {URL}/{folder}/{name}\n"  # noqa: E731
        py = (top("#", "template.py") + header("#", rev, deque) + "\n" + "".join(f"# {x}\n" for x in about(rev, deque))
              + usage(py_usage(rev, deque), "#") + py_class(rev, deque))
        cpp = (top("//", "template.cpp") + "#include <bits/stdc++.h>\nusing namespace std;\nusing ll = long long;\n\n"
               + header("//", rev, deque) + "\n" + "".join(f"// {x}\n" for x in about(rev, deque)) + usage(cpp_usage(rev, deque), "//")
               + cpp_class(rev, deque))
        write_template(os.path.join(path, "template.py"), py)
        write_template(os.path.join(path, "template.cpp"), cpp)
    print(f"{len(VARIANTS)} Fenwick hash templates in {DIR}")


if __name__ == "__main__":
    main()
