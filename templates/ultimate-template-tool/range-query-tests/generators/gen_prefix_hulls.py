"""Best prefix and suffix sums under adds: max / min of a[l] + ... + a[i] and of a[i] + ... + a[r] (and of
a[0] + ... + a[i] / a[i] + ... + a[n - 1], the whole array), with "add v to every element" (addAll) or "add v to a[l..r]"
(rangeAdd) updates. Plain lazy seg trees can't do this: an add of v gives the j-th prefix sum of a node v * j more, a
different amount for every j, so no tag fixes up a node's best.

    python3 gen_prefix_hulls.py

Every structure works on the prefix sums P[i] = a[0] + ... + a[i] (P[-1] = 0); an add of v to a[l..r] adds
v * (i - l + 1) to P[i] on l..r (a line in i) and v * (r - l + 1) to every P[i] after r. The best prefix sum of a[l..r]
is max(P[l..r]) - P[l - 1]; a suffix sum a[i] + ... + a[r] is P[r] - P[i - 1], so the min suffix sum of a[l..r] is
P[r] - max(P[l - 1..r - 1]) and the max one P[r] - min(P[l - 1..r - 1]). So one "side" of P answers two kinds of query
for free: the max side gives max prefix and min suffix sums, the min side min prefix and max suffix sums. Each
structure comes as max side, min side, and both (12 folders); that is the whole Pareto frontier, since a side's extra
queries cost no memory and no time. The whole-array queries need P[0..n-1] (prefixes) and P[-1..n-2] (suffixes), so
the hulls / trees hold P[0..n-2] and P[n - 1] (the whole sum) is kept apart: both stay as fast as a root read.

  convex-hull        addAll + the whole-array queries: one fixed hull of the points (i + 1, P[i]); a running total of
                     the adds is the query direction (binary search on the hull). O(1) adds of any sign.
  hull-bridge-tree   rangeAdd with any signs: a pow2 seg tree whose nodes keep only the bridge of their upper hull
                     and a progression tag (bridge_core.py); O(log^2 N) adds and range queries, O(1) addAll.
  kinetic-seg-tree   rangeAdd too: a kinetic seg tree (each node keeps its winner and how much more adding it takes
                     to change; adds only push one way, so a pair of prefix sums swaps at most once). Fast only while
                     the adds keep one sign: a switch rebuilds the tree, O(N).
  sqrt               rangeAdd with any signs, the least memory: sqrt(N log N) blocks, each a hull plus a pending
                     slope and constant.

Every structure also answers pointGet, rangeSum and sumAll from its prefix sums at no extra memory, so they carry those
too. (The old seg tree of hulls, N log N points, lost to the bridge tree on every count and was dropped.)

Lines in the code below end with a variant marker: @mx (max and both), @mn (min and both), @b (both only),
@xo (max only), @no (min only); unmarked lines go in all three. No fast.cpp versions yet. Then run
`python3 format_long_lines.py range-queries/addAll-` (from ultimate-template-tool) and `npm run gen:range-queries`
(in site/). Renamed folders (when the op list changes) leave the old ones behind: delete those by hand.
"""
import os
import re

from bridge_core import CORE_CPP, CORE_PY, MEMBERS_CPP, SIDES_CPP, SIDES_PY
from note_lang import FREE_OPS, write_template

DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "range-queries")
VARIANTS = {"max": {"mx", "xo"}, "min": {"mn", "no"}, "both": {"mx", "mn", "b"}}
MARK = re.compile(r"\s*(?:#|//) ?@(mx|mn|b|xo|no)$")


def pick(text, variant):
    keep = VARIANTS[variant]
    out = []
    for line in text.split("\n"):
        m = MARK.search(line)
        if m is None:
            out.append(line)
        elif m.group(1) in keep:
            out.append(line[:m.start()])
    return "\n".join(out)


PRELUDE = "#include <bits/stdc++.h>\nusing namespace std;\nusing ll = long long;\n\n"

# ------------------------------------------------------------------------------------------------ 1: fixed hull

HULL_PY = '''
# Best prefix / suffix sum of the whole array: max / min over i of a[0] + ... + a[i] or of a[i] + ... + a[n - 1], with
# addAll(v) (a[i] += v for every i).
# Why it works: adding v to every a[i] adds v * (i + 1) to the prefix sum P[i]. With added = the total of every addAll
# so far, P[i] = P0[i] + added * (i + 1), where P0 is the prefix sums you built with. The points (i + 1, P0[i]) never
# move, so the best P[i] is the hull point furthest in the direction (added, 1): the max is on the upper hull, the min
# on the lower hull, found by binary search. A suffix sum is a[i] + ... + a[n - 1] = P[n - 1] - P[i - 1] (P[-1] = 0), so
# the min suffix sum comes from the max prefix sums and the max suffix sum from the min ones: one hull serves both. The
# hulls hold P[0..n-2]; P[n - 1] (the whole sum) is kept apart, since prefixes need it and suffixes must skip it. Adds
# may have any sign, in any order. Values: any numbers (Python ints never overflow). For max / min over a range
# a[l..r], or for adds to a range, see the other prefix sum templates.


class PrefixSumHull:
    __slots__ = ("n", "P", "added", "up", "lo")  # @b
    __slots__ = ("n", "P", "added", "up")  # @xo
    __slots__ = ("n", "P", "added", "lo")  # @no

    # O(N)
    def __init__(self, arr):
        n = self.n = len(arr)
        self.added = 0  # the total of every addAll so far
        self.P = P = [0] * n  # P[i] = arr[0] + ... + arr[i], as built (before any add)
        s = 0
        for i, v in enumerate(arr):
            s += v
            P[i] = s
        self.up = self._hull(1)  # indices on the upper hull of P[0..n-2], left to right  # @mx
        self.lo = self._hull(-1)  # indices on the lower hull of P[0..n-2], left to right  # @mn

    def _hull(self, sign):  # the upper (sign 1) or lower (sign -1) hull of the points (i + 1, P[i]) for i < n - 1
        P, h = self.P, []
        for i in range(self.n - 1):
            # drop the last point unless it's strictly above (upper) / below (lower) the line from the one before to i
            while len(h) >= 2 and sign * ((h[-1] - h[-2]) * (P[i] - P[h[-2]]) - (P[h[-1]] - P[h[-2]]) * (i - h[-2])) >= 0:
                h.pop()
            h.append(i)
        return h

    def _at(self, i):  # P[i] now
        return self.P[i] + self.added * (i + 1)

    def _best(self, h, sign, res):  # the better of res and the best P[i] now on the hull h (max: sign 1, min: -1)
        if not h:
            return res
        P, d = self.P, self.added
        lo, hi = 0, len(h) - 1
        while lo < hi:  # along the hull the value gets better, then stops: find where
            m = (lo + hi) // 2
            i, j = h[m], h[m + 1]
            if sign * (P[j] - P[i] + d * (j - i)) > 0:
                lo = m + 1
            else:
                hi = m
        v = self._at(h[lo])
        return v if sign * (v - res) > 0 else res

    # O(1) -- a[i] += v for every i (any sign)
    def addAll(self, v):
        self.added += v

    # O(1) -- a[i]
    def pointGet(self, i):
        return self._at(i) - (self._at(i - 1) if i else 0)

    # O(1) -- a[l] + ... + a[r]
    def rangeSum(self, l, r):
        return self._at(r) - (self._at(l - 1) if l else 0)

    # O(1) -- a[0] + ... + a[n - 1]
    def sumAll(self):
        return self._at(self.n - 1)

    # O(logN) -- max over i of a[0] + ... + a[i] (a non-empty prefix)  # @mx
    def maxPrefixSumStartingAtIdx0(self):  # @mx
        return self._best(self.up, 1, self._at(self.n - 1))  # @mx
  # @mx
    # O(logN) -- min over i of a[i] + ... + a[n - 1] (a non-empty suffix)  # @mx
    def minSuffixSumEndingAtLastIdx(self):  # @mx
        return self._at(self.n - 1) - self._best(self.up, 1, 0)  # @mx
  # @b
    # O(logN) -- min over i of a[0] + ... + a[i] (a non-empty prefix)  # @mn
    def minPrefixSumStartingAtIdx0(self):  # @mn
        return self._best(self.lo, -1, self._at(self.n - 1))  # @mn
  # @mn
    # O(logN) -- max over i of a[i] + ... + a[n - 1] (a non-empty suffix)  # @mn
    def maxSuffixSumEndingAtLastIdx(self):  # @mn
        return self._at(self.n - 1) - self._best(self.lo, -1, 0)  # @mn

    # O(N) -- the whole array as it is now
    def getAll(self):
        P, d = self.P, self.added
        return [P[i] - (P[i - 1] if i else 0) + d for i in range(self.n)]
'''

HULL_CPP = '''
// Best prefix / suffix sum of the whole array: max / min over i of a[0] + ... + a[i] or of a[i] + ... + a[n - 1], with
// addAll(v) (a[i] += v for every i).
// Why it works: adding v to every a[i] adds v * (i + 1) to the prefix sum P[i]. With added = the total of every addAll
// so far, P[i] = P0[i] + added * (i + 1), where P0 is the prefix sums you built with. The points (i + 1, P0[i]) never
// move, so the best P[i] is the hull point furthest in the direction (added, 1): the max is on the upper hull, the min
// on the lower hull, found by binary search. A suffix sum is a[i] + ... + a[n - 1] = P[n - 1] - P[i - 1] (P[-1] = 0), so
// the min suffix sum comes from the max prefix sums and the max suffix sum from the min ones: one hull serves both. The
// hulls hold P[0..n-2]; P[n - 1] (the whole sum) is kept apart, since prefixes need it and suffixes must skip it. Adds
// may have any sign, in any order. T: int, long long, ...; every sum is kept in S (long long for small T); hull tests
// use __int128. For max / min over a range a[l..r], or for adds to a range, see the other prefix sum templates.
template <typename T>
struct PrefixSumHull {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    int n;
    S added = 0;  // the total of every addAll so far
    vector<S> P;  // P[i] = a[0] + ... + a[i], as built (before any add)
    vector<int> up;  // indices on the upper hull of P[0..n-2], left to right  // @mx
    vector<int> lo;  // indices on the lower hull of P[0..n-2], left to right  // @mn

    // O(N)
    explicit PrefixSumHull(const vector<T>& a) : n((int)a.size()), P(a.size()) {
        S s = 0;
        for (int i = 0; i < n; i++) P[i] = s += a[i];
        up = hull(1);  // @mx
        lo = hull(-1);  // @mn
    }

    // the upper (sign 1) or lower (sign -1) hull of the points (i + 1, P[i]) for i < n - 1
    vector<int> hull(int sign) const {
        vector<int> h;
        for (int i = 0; i < n - 1; i++) {
            // drop the last point unless it's strictly above (upper) / below (lower) the line from the one before to i
            while (h.size() >= 2) {
                int a = h[h.size() - 2], b = h.back();
                __int128 cr = (__int128)(b - a) * (P[i] - P[a]) - (__int128)(P[b] - P[a]) * (i - a);
                if (sign > 0 ? cr >= 0 : cr <= 0) h.pop_back();
                else break;
            }
            h.push_back(i);
        }
        return h;
    }

    S at(int i) const { return P[i] + added * (i + 1); }  // P[i] now

    // the better of res and the best P[i] now on the hull h (max: sign 1, min: sign -1)
    S best(const vector<int>& h, int sign, S res) const {
        if (h.empty()) return res;
        int lo_ = 0, hi_ = (int)h.size() - 1;
        while (lo_ < hi_) {  // along the hull the value gets better, then stops: find where
            int m = (lo_ + hi_) / 2, i = h[m], j = h[m + 1];
            S gain = P[j] - P[i] + added * (j - i);
            if (sign > 0 ? gain > 0 : gain < 0) lo_ = m + 1;
            else hi_ = m;
        }
        S v = at(h[lo_]);
        return (sign > 0 ? v > res : v < res) ? v : res;
    }

    // O(1) -- a[i] += v for every i (any sign)
    void addAll(T v) { added += v; }

    // O(1) -- a[i]
    T pointGet(int i) const { return T(at(i) - (i ? at(i - 1) : S(0))); }

    // O(1) -- a[l] + ... + a[r]
    S rangeSum(int l, int r) const { return at(r) - (l ? at(l - 1) : S(0)); }

    // O(1) -- a[0] + ... + a[n - 1]
    S sumAll() const { return at(n - 1); }

    // O(logN) -- max over i of a[0] + ... + a[i] (a non-empty prefix)  // @mx
    S maxPrefixSumStartingAtIdx0() const { return best(up, 1, at(n - 1)); }  // @mx
  // @mx
    // O(logN) -- min over i of a[i] + ... + a[n - 1] (a non-empty suffix)  // @mx
    S minSuffixSumEndingAtLastIdx() const { return at(n - 1) - best(up, 1, S(0)); }  // @mx
  // @b
    // O(logN) -- min over i of a[0] + ... + a[i] (a non-empty prefix)  // @mn
    S minPrefixSumStartingAtIdx0() const { return best(lo, -1, at(n - 1)); }  // @mn
  // @mn
    // O(logN) -- max over i of a[i] + ... + a[n - 1] (a non-empty suffix)  // @mn
    S maxSuffixSumEndingAtLastIdx() const { return at(n - 1) - best(lo, -1, S(0)); }  // @mn

    // O(N) -- the whole array as it is now
    vector<T> getAll() const {
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = T(P[i] - (i ? P[i - 1] : S(0)) + added);
        return out;
    }
};
'''

# ------------------------------------------------------------------------------------------------ 2: hull bridge tree

BRIDGE_PY = '''
# Best prefix / suffix sum of any range: max / min over l <= i <= r of a[l] + ... + a[i] or of a[i] + ... + a[r], with
# rangeAdd(l, r, v) and addAll(v), adds of any sign in any order.
# Why: an add of v to a[l..r] adds v * (i - l + 1) to each prefix sum P[i] on l..r and v * (r - l + 1) after r: an
# arithmetic progression on a range of P. The best prefix sum of a[l..r] is max(P[l..r]) - P[l - 1]; the min suffix sum
# is P[r] - max(P[l - 1..r - 1]) and the max one P[r] - min(P[l - 1..r - 1]) (P[-1] = 0), so max prefix and min suffix
# sums use the max side, min prefix and max suffix sums the min side. The points (i, P[i]) sit in a seg tree whose nodes
# keep only the bridge of their upper hull (the hull edge crossing from the left child to the right one, see _pull)
# and a tag "index i gains base + step * i": a progression added to a whole node keeps its hull, so only the O(log N)
# nodes an add cuts get a new bridge, O(log N) each. A max walks down the bridges. The tree holds P[0..n-2] and
# tot = P[n - 1] (the whole sum) is kept apart, so the whole-array queries walk down from the root only. Values: any
# numbers (Python ints never overflow). For faster queries while your adds keep one sign, see the kinetic prefix sum
# template.


class PrefixSumBridgeTree:
    __slots__ = ("n", "m", "tot", "size", "log", "val", "base", "step", "sides")

    # O(N)
    def __init__(self, arr):
        n = self.n = len(arr)
        self.m = n - 1  # the tree holds P[0..m-1]
        P = [0] * n
        s = 0
        for i, v in enumerate(arr):
            s += v
            P[i] = s
        self.tot = s  # P[n - 1], the whole sum
        self._build(P[:-1])
__SIDES__
        self._bridges()
__CORE__
    def _at(self, i):  # P[i] now (P[-1] = 0)
        if i < 0:
            return 0
        return self.tot if i == self.m else self._get(i)

    def _best(self, lo, hi, side):  # max (max side) / min (min side) of P[i] now over lo <= i <= hi, -1 <= lo <= hi <= n - 1
        vals = []
        if lo < 0:  # P[-1] = 0
            vals.append(0)
            lo = 0
        if hi == self.m:  # P[n - 1] = tot
            vals.append(self.tot)
            hi -= 1
        if lo <= hi:
            vals.append(self._query(1, self.log, lo, hi, 0, 0, side))
        return max(vals) if side[0] > 0 else min(vals)

    # O(log^2 N) -- a[i] += v for l <= i <= r (any sign)
    def rangeAdd(self, l, r, v):
        m = self.m
        self.tot += v * (r - l + 1)
        if l < m:
            self._update(1, self.log, l, min(r, m - 1), v * (1 - l), v)  # P[i] += v * (i - l + 1) on l..r
            if r + 1 < m:
                self._update(1, self.log, r + 1, m - 1, v * (r - l + 1), 0)  # and v * (r - l + 1) after r

    # O(1) -- a[i] += v for every i (any sign)
    def addAll(self, v):
        self.tot += v * self.n
        if self.m:
            self._apply(1, v, v)  # P[i] += v * (i + 1)

    # O(logN) -- a[i]
    def pointGet(self, i):
        return self._at(i) - self._at(i - 1)

    # O(logN) -- a[l] + ... + a[r]
    def rangeSum(self, l, r):
        return self._at(r) - self._at(l - 1)

    # O(1) -- a[0] + ... + a[n - 1]
    def sumAll(self):
        return self.tot

    # O(log^2 N) -- max over l <= i <= r of a[l] + ... + a[i]  # @mx
    def maxPrefixSum(self, l, r):  # @mx
        return self._best(l, r, self.sides[0]) - self._at(l - 1)  # @mx
  # @mx
    # O(logN) -- max over i of a[0] + ... + a[i] (a non-empty prefix)  # @mx
    def maxPrefixSumStartingAtIdx0(self):  # @mx
        return self._best(0, self.n - 1, self.sides[0])  # @mx
  # @mx
    # O(log^2 N) -- min over l <= i <= r of a[i] + ... + a[r]  # @mx
    def minSuffixSum(self, l, r):  # @mx
        return self._at(r) - self._best(l - 1, r - 1, self.sides[0])  # @mx
  # @mx
    # O(logN) -- min over i of a[i] + ... + a[n - 1] (a non-empty suffix)  # @mx
    def minSuffixSumEndingAtLastIdx(self):  # @mx
        return self.tot - self._best(-1, self.n - 2, self.sides[0])  # @mx
  # @b
    # O(log^2 N) -- min over l <= i <= r of a[l] + ... + a[i]  # @mn
    def minPrefixSum(self, l, r):  # @mn
        return self._best(l, r, self.sides[-1]) - self._at(l - 1)  # @mn
  # @mn
    # O(logN) -- min over i of a[0] + ... + a[i] (a non-empty prefix)  # @mn
    def minPrefixSumStartingAtIdx0(self):  # @mn
        return self._best(0, self.n - 1, self.sides[-1])  # @mn
  # @mn
    # O(log^2 N) -- max over l <= i <= r of a[i] + ... + a[r]  # @mn
    def maxSuffixSum(self, l, r):  # @mn
        return self._at(r) - self._best(l - 1, r - 1, self.sides[-1])  # @mn
  # @mn
    # O(logN) -- max over i of a[i] + ... + a[n - 1] (a non-empty suffix)  # @mn
    def maxSuffixSumEndingAtLastIdx(self):  # @mn
        return self.tot - self._best(-1, self.n - 2, self.sides[-1])  # @mn

    # O(N) -- the whole array as it is now
    def getAll(self):
        P = self._values() + [self.tot]
        return [P[i] - (P[i - 1] if i else 0) for i in range(self.n)]
'''

BRIDGE_CPP = '''
// Best prefix / suffix sum of any range: max / min over l <= i <= r of a[l] + ... + a[i] or of a[i] + ... + a[r], with
// rangeAdd(l, r, v) and addAll(v), adds of any sign in any order.
// Why: an add of v to a[l..r] adds v * (i - l + 1) to each prefix sum P[i] on l..r and v * (r - l + 1) after r: an
// arithmetic progression on a range of P. The best prefix sum of a[l..r] is max(P[l..r]) - P[l - 1]; the min suffix sum
// is P[r] - max(P[l - 1..r - 1]) and the max one P[r] - min(P[l - 1..r - 1]) (P[-1] = 0), so max prefix and min suffix
// sums use the max side, min prefix and max suffix sums the min side. The points (i, P[i]) sit in a seg tree whose nodes
// keep only the bridge of their upper hull (the hull edge crossing from the left child to the right one, see pull) and
// a tag "index i gains base + step * i": a progression added to a whole node keeps its hull, so only the O(log N) nodes
// an add cuts get a new bridge, O(log N) each. A max walks down the bridges. The tree holds P[0..n-2] and tot = P[n - 1]
// (the whole sum) is kept apart, so the whole-array queries walk down from the root only. T: int, long long, ...; every
// sum is kept in S (long long for small T); hull tests use __int128 (a value times two index gaps must fit). For faster
// queries while your adds keep one sign, see the kinetic prefix sum template.
template <typename T>
struct PrefixSumBridgeTree {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
__MEMBERS__
    int n;
    S tot;  // P[n - 1], the whole sum (the tree holds P[0..n-2])

    // O(N)
    explicit PrefixSumBridgeTree(const vector<T>& a) : n((int)a.size()) {
        vector<S> P(n);
        S s = 0;
        for (int i = 0; i < n; i++) P[i] = s += a[i];
        tot = s;
        P.pop_back();
        build(move(P));
__SIDES__
        bridges();
    }
__CORE__
    S at(int i) const { return i < 0 ? S(0) : i == m ? tot : get(i); }  // P[i] now (P[-1] = 0)

    // max (max side) / min (min side) of P[i] now over from <= i <= to, for -1 <= from <= to <= n - 1
    S bestP(const Side& sd, int from, int to) const {
        S res = 0;
        bool any = false;
        if (from < 0) res = 0, any = true, from = 0;  // P[-1] = 0
        if (to == m) {  // P[n - 1] = tot
            if (!any || (sd.sg > 0 ? tot > res : tot < res)) res = tot, any = true;
            to--;
        }
        if (from <= to) query(sd, 1, lg, from, to, 0, 0, any, res);
        return res;
    }

    // O(log^2 N) -- a[i] += v for l <= i <= r (any sign)
    void rangeAdd(int l, int r, T v) {
        S w = v;
        tot += w * (r - l + 1);
        if (l >= m) return;
        update(1, lg, l, min(r, m - 1), w * (1 - l), w);  // P[i] += v * (i - l + 1) on l..r
        if (r + 1 < m) update(1, lg, r + 1, m - 1, w * (r - l + 1), 0);  // and v * (r - l + 1) after r
    }

    // O(1) -- a[i] += v for every i (any sign)
    void addAll(T v) {
        tot += S(v) * n;
        if (m) apply(1, v, v);  // P[i] += v * (i + 1)
    }

    // O(logN) -- a[i]
    T pointGet(int i) const { return T(at(i) - at(i - 1)); }

    // O(logN) -- a[l] + ... + a[r]
    S rangeSum(int l, int r) const { return at(r) - at(l - 1); }

    // O(1) -- a[0] + ... + a[n - 1]
    S sumAll() const { return tot; }

    // O(log^2 N) -- max over l <= i <= r of a[l] + ... + a[i]  // @mx
    S maxPrefixSum(int l, int r) const { return bestP(sides.front(), l, r) - at(l - 1); }  // @mx
  // @mx
    // O(logN) -- max over i of a[0] + ... + a[i] (a non-empty prefix)  // @mx
    S maxPrefixSumStartingAtIdx0() const { return bestP(sides.front(), 0, n - 1); }  // @mx
  // @mx
    // O(log^2 N) -- min over l <= i <= r of a[i] + ... + a[r]  // @mx
    S minSuffixSum(int l, int r) const { return at(r) - bestP(sides.front(), l - 1, r - 1); }  // @mx
  // @mx
    // O(logN) -- min over i of a[i] + ... + a[n - 1] (a non-empty suffix)  // @mx
    S minSuffixSumEndingAtLastIdx() const { return tot - bestP(sides.front(), -1, n - 2); }  // @mx
  // @b
    // O(log^2 N) -- min over l <= i <= r of a[l] + ... + a[i]  // @mn
    S minPrefixSum(int l, int r) const { return bestP(sides.back(), l, r) - at(l - 1); }  // @mn
  // @mn
    // O(logN) -- min over i of a[0] + ... + a[i] (a non-empty prefix)  // @mn
    S minPrefixSumStartingAtIdx0() const { return bestP(sides.back(), 0, n - 1); }  // @mn
  // @mn
    // O(log^2 N) -- max over l <= i <= r of a[i] + ... + a[r]  // @mn
    S maxSuffixSum(int l, int r) const { return at(r) - bestP(sides.back(), l - 1, r - 1); }  // @mn
  // @mn
    // O(logN) -- max over i of a[i] + ... + a[n - 1] (a non-empty suffix)  // @mn
    S maxSuffixSumEndingAtLastIdx() const { return tot - bestP(sides.back(), -1, n - 2); }  // @mn

    // O(N) -- the whole array as it is now
    vector<T> getAll() const {
        vector<S> P(m);
        values(1, lg, 0, 0, P);
        P.push_back(tot);
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = T(P[i] - (i ? P[i - 1] : S(0)));
        return out;
    }
};
'''

# ------------------------------------------------------------------------------------------------ 3: kinetic seg tree

SIGN_DOC = '''Speed depends on the SIGNS of your adds (any sign is allowed and always correct):
  - adds that keep one sign (all >= 0, or all <= 0; 0 is free): O(log^2 N) amortized each
  - each switch of sign (an add < 0 after adds > 0, or the other way): one extra O(N) rebuild
  - signs that switch often (worst: alternating): O(N) per add, so use the hull bridge template instead
The tree starts set up for adds >= 0, so a first add < 0 counts as a switch.'''

KIN_PY = '''
# Best prefix / suffix sum of any range: max / min over l <= i <= r of a[l] + ... + a[i] or of a[i] + ... + a[r], with
# rangeAdd(l, r, v) and addAll(v).
# __SIGN_DOC__
# Why: an add of v to a[l..r] adds v * (i - l + 1) to each prefix sum P[i] on l..r and v * (r - l + 1) after r. The
# best prefix sum of a[l..r] is max(P[l..r]) - P[l - 1]; the min suffix sum is P[r] - max(P[l - 1..r - 1]) and the max
# one P[r] - min(P[l - 1..r - 1]) (P[-1] = 0), so max prefix and min suffix sums use the max side, min prefix and max
# suffix sums the min side. Treat P[i] as a line with slope i + 1: an add raises the lines on l..r by v times their
# slope ("heat") plus a constant. Each node keeps its winner (the index of its max / min P now) and melt = how much more
# heat it takes before some winner below it changes; heat below a node's melt is just a lazy tag. Two lines cross once,
# so while the heat only grows (one sign) each pair swaps at most once, which bounds the work; for adds of the other
# sign the tree is rebuilt with slopes -(i + 1). The tree holds P[0..n-2] and tot = P[n - 1] (the whole sum) is kept
# apart, so the whole-array queries read only the root and tot. Values: any numbers (Python ints never overflow).


class KineticPrefixSumTree:
    __slots__ = ("n", "m", "sgn", "tot", "heat", "add", "mxI", "mxV", "mxM", "mnI", "mnV", "mnM")  # @b
    __slots__ = ("n", "m", "sgn", "tot", "heat", "add", "mxI", "mxV", "mxM")  # @xo
    __slots__ = ("n", "m", "sgn", "tot", "heat", "add", "mnI", "mnV", "mnM")  # @no

    # O(N)
    def __init__(self, arr):
        n = self.n = len(arr)
        self.m = n - 1  # the tree holds P[0..m-1]
        P = [0] * n
        s = 0
        for i, v in enumerate(arr):
            s += v
            P[i] = s
        self.tot = s  # P[n - 1], the whole sum
        self._reset(P, 1)

    def _reset(self, P, sgn):  # build over the prefix sums P[0..m-1], for adds of sign sgn (slopes sgn * (i + 1))
        m = self.m
        self.sgn = sgn
        self.heat = [0] * (4 * m)  # pending heat for the children (each line rises by heat * its slope) ...
        self.add = [0] * (4 * m)  # ... and pending constant
        self.mxI, self.mxV, self.mxM = [0] * (4 * m), [0] * (4 * m), [0] * (4 * m)  # winner index, its P now, melt  # @mx
        self.mnI, self.mnV, self.mnM = [0] * (4 * m), [0] * (4 * m), [0] * (4 * m)  # the same for the min  # @mn
        if m:
            self._build(1, 0, m - 1, P)

    def _build(self, x, tl, tr, P):
        if tl == tr:
            self.mxI[x], self.mxV[x], self.mxM[x] = tl, P[tl], INF  # @mx
            self.mnI[x], self.mnV[x], self.mnM[x] = tl, P[tl], INF  # @mn
            return
        tm = (tl + tr) // 2
        self._build(2 * x, tl, tm, P)
        self._build(2 * x + 1, tm + 1, tr, P)
        self._pull(x)

    def _apply(self, x, h, c):  # every line under x rises by h * slope + c
        sgn = self.sgn
        self.mxV[x] += sgn * (self.mxI[x] + 1) * h + c  # @mx
        self.mxM[x] -= h  # @mx
        self.mnV[x] += sgn * (self.mnI[x] + 1) * h + c  # @mn
        self.mnM[x] -= h  # @mn
        self.heat[x] += h
        self.add[x] += c

    def _push(self, x):
        h, c = self.heat[x], self.add[x]
        if h or c:
            self._apply(2 * x, h, c)
            self._apply(2 * x + 1, h, c)
            self.heat[x] = self.add[x] = 0

    def _pull(self, x):
        sgn, L, R = self.sgn, 2 * x, 2 * x + 1
        mxI, mxV, mxM = self.mxI, self.mxV, self.mxM  # @mx
        i, j = mxI[L], mxI[R]  # max: the larger P wins, on a tie the steeper line (it stays ahead as heat grows)  # @mx
        ki, kj = sgn * (i + 1), sgn * (j + 1)  # @mx
        w, o = (L, R) if mxV[L] > mxV[R] or mxV[L] == mxV[R] and ki >= kj else (R, L)  # @mx
        kw, ko = sgn * (mxI[w] + 1), sgn * (mxI[o] + 1)  # @mx
        mxI[x], mxV[x] = mxI[w], mxV[w]  # @mx
        melt = mxM[L] if mxM[L] < mxM[R] else mxM[R]  # @mx
        if ko > kw:  # the loser is steeper: it catches up after (gap / slope difference) more heat, rounded up  # @mx
            catch = (mxV[w] - mxV[o] + ko - kw - 1) // (ko - kw)  # @mx
            melt = catch if catch < melt else melt  # @mx
        mxM[x] = melt  # @mx
        mnI, mnV, mnM = self.mnI, self.mnV, self.mnM  # @mn
        i, j = mnI[L], mnI[R]  # min: the smaller P wins, on a tie the flatter line  # @mn
        ki, kj = sgn * (i + 1), sgn * (j + 1)  # @mn
        w, o = (L, R) if mnV[L] < mnV[R] or mnV[L] == mnV[R] and ki <= kj else (R, L)  # @mn
        kw, ko = sgn * (mnI[w] + 1), sgn * (mnI[o] + 1)  # @mn
        mnI[x], mnV[x] = mnI[w], mnV[w]  # @mn
        melt = mnM[L] if mnM[L] < mnM[R] else mnM[R]  # @mn
        if ko < kw:  # the loser is flatter: it drops below after (gap / slope difference) more heat, rounded up  # @mn
            catch = (mnV[o] - mnV[w] + kw - ko - 1) // (kw - ko)  # @mn
            melt = catch if catch < melt else melt  # @mn
        mnM[x] = melt  # @mn

    def _heat(self, x, tl, tr, l, r, h, c):  # lines on l..r rise by h * slope + c (h >= 0)
        if r < tl or tr < l:
            return
        if l <= tl and tr <= r and h < self.mxM[x] and h < self.mnM[x]:  # (no winner below x changes)  # @b
        if l <= tl and tr <= r and h < self.mxM[x]:  # (no winner below x changes)  # @xo
        if l <= tl and tr <= r and h < self.mnM[x]:  # (no winner below x changes)  # @no
            self._apply(x, h, c)
            return
        self._push(x)  # (a leaf never gets here: its melt is infinite)
        tm = (tl + tr) // 2
        self._heat(2 * x, tl, tm, l, r, h, c)
        self._heat(2 * x + 1, tm + 1, tr, l, r, h, c)
        self._pull(x)

    def _query(self, x, tl, tr, l, r, V, sign):  # max (sign 1) / min (sign -1) of P[i] now over l..r, V = mxV / mnV
        if l <= tl and tr <= r:
            return V[x]
        self._push(x)
        tm = (tl + tr) // 2
        if r <= tm:
            return self._query(2 * x, tl, tm, l, r, V, sign)
        if l > tm:
            return self._query(2 * x + 1, tm + 1, tr, l, r, V, sign)
        a = self._query(2 * x, tl, tm, l, r, V, sign)
        b = self._query(2 * x + 1, tm + 1, tr, l, r, V, sign)
        return a if sign * (a - b) >= 0 else b

    def _at(self, i):  # P[i] now (P[-1] = 0)
        if i < 0:
            return 0
        if i == self.m:
            return self.tot
        return self._query(1, 0, self.m - 1, i, i, self.mxV, 1)  # @mx
        return self._query(1, 0, self.m - 1, i, i, self.mnV, -1)  # @no

    def _best(self, lo, hi, V, sign):  # max (sign 1) / min (sign -1) of P[i] now over lo <= i <= hi, -1 <= lo <= hi <= n - 1
        vals = []
        if lo < 0:  # P[-1] = 0
            vals.append(0)
            lo = 0
        if hi == self.m:  # P[n - 1] = tot
            vals.append(self.tot)
            hi -= 1
        if lo <= hi:
            vals.append(self._query(1, 0, self.m - 1, lo, hi, V, sign))
        return max(vals) if sign > 0 else min(vals)

    def _prefixes(self):  # P[0..m-1] now (pushes every tag down)
        out = []

        def walk(x, tl, tr):
            if tl == tr:
                out.append(self.mxV[x])  # @mx
                out.append(self.mnV[x])  # @no
                return
            self._push(x)
            tm = (tl + tr) // 2
            walk(2 * x, tl, tm)
            walk(2 * x + 1, tm + 1, tr)

        if self.m:
            walk(1, 0, self.m - 1)
        return out

    def _add(self, l, r, v):
        if v == 0:
            return
        m = self.m
        self.tot += v * (r - l + 1)
        if l >= m:  # (only P[n - 1] moves)
            return
        if (v > 0) != (self.sgn > 0):  # the other sign: rebuild with flipped slopes, O(N)
            self._reset(self._prefixes(), -self.sgn)
        self._heat(1, 0, m - 1, l, min(r, m - 1), v if v > 0 else -v, -v * l)  # P[i] += v * (i - l + 1) on l..r
        if r + 1 < m:
            self._heat(1, 0, m - 1, r + 1, m - 1, 0, v * (r - l + 1))  # and v * (r - l + 1) after r

    # O(log^2 N) amortized -- a[i] += v for l <= i <= r, while your adds keep one sign; a switch of sign rebuilds, O(N)
    def rangeAdd(self, l, r, v):
        self._add(l, r, v)

    # O(log^2 N) amortized -- a[i] += v for every i, while your adds keep one sign; a switch of sign rebuilds, O(N)
    def addAll(self, v):
        self._add(0, self.n - 1, v)

    # O(logN) -- a[i]
    def pointGet(self, i):
        return self._at(i) - self._at(i - 1)

    # O(logN) -- a[l] + ... + a[r]
    def rangeSum(self, l, r):
        return self._at(r) - self._at(l - 1)

    # O(1) -- a[0] + ... + a[n - 1]
    def sumAll(self):
        return self.tot

    # O(logN) -- max over l <= i <= r of a[l] + ... + a[i]  # @mx
    def maxPrefixSum(self, l, r):  # @mx
        return self._best(l, r, self.mxV, 1) - self._at(l - 1)  # @mx
  # @mx
    # O(1) -- max over i of a[0] + ... + a[i] (a non-empty prefix)  # @mx
    def maxPrefixSumStartingAtIdx0(self):  # @mx
        return self._best(0, self.n - 1, self.mxV, 1)  # @mx
  # @mx
    # O(logN) -- min over l <= i <= r of a[i] + ... + a[r]  # @mx
    def minSuffixSum(self, l, r):  # @mx
        return self._at(r) - self._best(l - 1, r - 1, self.mxV, 1)  # @mx
  # @mx
    # O(1) -- min over i of a[i] + ... + a[n - 1] (a non-empty suffix)  # @mx
    def minSuffixSumEndingAtLastIdx(self):  # @mx
        return self.tot - self._best(-1, self.n - 2, self.mxV, 1)  # @mx
  # @b
    # O(logN) -- min over l <= i <= r of a[l] + ... + a[i]  # @mn
    def minPrefixSum(self, l, r):  # @mn
        return self._best(l, r, self.mnV, -1) - self._at(l - 1)  # @mn
  # @mn
    # O(1) -- min over i of a[0] + ... + a[i] (a non-empty prefix)  # @mn
    def minPrefixSumStartingAtIdx0(self):  # @mn
        return self._best(0, self.n - 1, self.mnV, -1)  # @mn
  # @mn
    # O(logN) -- max over l <= i <= r of a[i] + ... + a[r]  # @mn
    def maxSuffixSum(self, l, r):  # @mn
        return self._at(r) - self._best(l - 1, r - 1, self.mnV, -1)  # @mn
  # @mn
    # O(1) -- max over i of a[i] + ... + a[n - 1] (a non-empty suffix)  # @mn
    def maxSuffixSumEndingAtLastIdx(self):  # @mn
        return self.tot - self._best(-1, self.n - 2, self.mnV, -1)  # @mn

    # O(N) -- the whole array as it is now
    def getAll(self):
        P = self._prefixes() + [self.tot]
        return [P[i] - (P[i - 1] if i else 0) for i in range(self.n)]


INF = float("inf")  # a leaf's melt: no heat changes a single line's winner
'''

KIN_CPP = '''
// Best prefix / suffix sum of any range: max / min over l <= i <= r of a[l] + ... + a[i] or of a[i] + ... + a[r], with
// rangeAdd(l, r, v) and addAll(v).
// __SIGN_DOC__
// Why: an add of v to a[l..r] adds v * (i - l + 1) to each prefix sum P[i] on l..r and v * (r - l + 1) after r. The
// best prefix sum of a[l..r] is max(P[l..r]) - P[l - 1]; the min suffix sum is P[r] - max(P[l - 1..r - 1]) and the max
// one P[r] - min(P[l - 1..r - 1]) (P[-1] = 0), so max prefix and min suffix sums use the max side, min prefix and max
// suffix sums the min side. Treat P[i] as a line with slope i + 1: an add raises the lines on l..r by v times their
// slope ("heat") plus a constant. Each node keeps its winner (the index of its max / min P now) and melt = how much more
// heat it takes before some winner below it changes; heat below a node's melt is just a lazy tag. Two lines cross once,
// so while the heat only grows (one sign) each pair swaps at most once, which bounds the work; for adds of the other
// sign the tree is rebuilt with slopes -(i + 1). The tree holds P[0..n-2] and tot = P[n - 1] (the whole sum) is kept
// apart, so the whole-array queries read only the root and tot. T: int, long long, ...; every sum is kept in S (long
// long for small T); crossing points use __int128.
template <typename T>
struct KineticPrefixSumTree {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    static constexpr S INF = numeric_limits<S>::max();  // a leaf's melt: no heat changes a single line's winner
    int n, m, sgn;  // the tree holds P[0..m-1], m = n - 1
    S tot = 0;  // P[n - 1], the whole sum
    vector<S> heat, add;  // pending heat for the children (each line rises by heat * its slope) and pending constant
    vector<int> mxI;  // @mx
    vector<S> mxV, mxM;  // max: winner index, its P now, melt  // @mx
    vector<int> mnI;  // @mn
    vector<S> mnV, mnM;  // the same for the min  // @mn

    // O(N)
    explicit KineticPrefixSumTree(const vector<T>& a) : n((int)a.size()), m(n - 1) {
        vector<S> P(n);
        S s = 0;
        for (int i = 0; i < n; i++) P[i] = s += a[i];
        tot = s;
        reset(P, 1);
    }

    // build over the prefix sums P[0..m-1], for adds of sign sg (slopes sg * (i + 1))
    void reset(const vector<S>& P, int sg) {
        sgn = sg;
        heat.assign(4 * m, 0), add.assign(4 * m, 0);
        mxI.assign(4 * m, 0), mxV.assign(4 * m, 0), mxM.assign(4 * m, 0);  // @mx
        mnI.assign(4 * m, 0), mnV.assign(4 * m, 0), mnM.assign(4 * m, 0);  // @mn
        if (m) build(1, 0, m - 1, P);
    }

    void build(int x, int tl, int tr, const vector<S>& P) {
        if (tl == tr) {
            mxI[x] = tl, mxV[x] = P[tl], mxM[x] = INF;  // @mx
            mnI[x] = tl, mnV[x] = P[tl], mnM[x] = INF;  // @mn
            return;
        }
        int tm = (tl + tr) / 2;
        build(2 * x, tl, tm, P);
        build(2 * x + 1, tm + 1, tr, P);
        pull(x);
    }

    S slope(int i) const { return S(sgn) * (i + 1); }

    // every line under x rises by h * slope + c
    void apply(int x, S h, S c) {
        mxV[x] += slope(mxI[x]) * h + c;  // @mx
        if (mxM[x] != INF) mxM[x] -= h;  // @mx
        mnV[x] += slope(mnI[x]) * h + c;  // @mn
        if (mnM[x] != INF) mnM[x] -= h;  // @mn
        heat[x] += h, add[x] += c;
    }

    void push(int x) {
        if (heat[x] || add[x]) {
            apply(2 * x, heat[x], add[x]), apply(2 * x + 1, heat[x], add[x]);
            heat[x] = add[x] = 0;
        }
    }

    // how much more heat until a line `gap` behind, `faster` steeper per unit of heat, catches up (rounded up)
    static S catchUp(__int128 gap, S faster) {
        __int128 t = (gap + faster - 1) / faster;
        return t >= (__int128)INF ? INF : S(t);
    }

    void pull(int x) {
        int L = 2 * x, R = 2 * x + 1;
        {  // max: the larger P wins, on a tie the steeper line (it stays ahead as heat grows)  // @mx
            bool left = mxV[L] > mxV[R] || (mxV[L] == mxV[R] && slope(mxI[L]) >= slope(mxI[R]));  // @mx
            int w = left ? L : R, o = left ? R : L;  // @mx
            mxI[x] = mxI[w], mxV[x] = mxV[w];  // @mx
            mxM[x] = min(mxM[L], mxM[R]);  // @mx
            S kw = slope(mxI[w]), ko = slope(mxI[o]);  // @mx
            if (ko > kw) mxM[x] = min(mxM[x], catchUp((__int128)mxV[w] - mxV[o], ko - kw));  // @mx
        }  // @mx
        {  // min: the smaller P wins, on a tie the flatter line  // @mn
            bool left = mnV[L] < mnV[R] || (mnV[L] == mnV[R] && slope(mnI[L]) <= slope(mnI[R]));  // @mn
            int w = left ? L : R, o = left ? R : L;  // @mn
            mnI[x] = mnI[w], mnV[x] = mnV[w];  // @mn
            mnM[x] = min(mnM[L], mnM[R]);  // @mn
            S kw = slope(mnI[w]), ko = slope(mnI[o]);  // @mn
            if (ko < kw) mnM[x] = min(mnM[x], catchUp((__int128)mnV[o] - mnV[w], kw - ko));  // @mn
        }  // @mn
    }

    // lines on l..r rise by h * slope + c (h >= 0)
    void heatUp(int x, int tl, int tr, int l, int r, S h, S c) {
        if (r < tl || tr < l) return;
        if (l <= tl && tr <= r && h < mxM[x] && h < mnM[x]) {  // (no winner below x changes)  // @b
        if (l <= tl && tr <= r && h < mxM[x]) {  // (no winner below x changes)  // @xo
        if (l <= tl && tr <= r && h < mnM[x]) {  // (no winner below x changes)  // @no
            apply(x, h, c);
            return;
        }
        push(x);  // (a leaf never gets here: its melt is infinite)
        int tm = (tl + tr) / 2;
        heatUp(2 * x, tl, tm, l, r, h, c);
        heatUp(2 * x + 1, tm + 1, tr, l, r, h, c);
        pull(x);
    }

    // max (sign 1) / min (sign -1) of P[i] now over l..r, V = mxV / mnV
    S query(int x, int tl, int tr, int l, int r, const vector<S>& V, int sign) {
        if (l <= tl && tr <= r) return V[x];
        push(x);
        int tm = (tl + tr) / 2;
        if (r <= tm) return query(2 * x, tl, tm, l, r, V, sign);
        if (l > tm) return query(2 * x + 1, tm + 1, tr, l, r, V, sign);
        S a = query(2 * x, tl, tm, l, r, V, sign), b = query(2 * x + 1, tm + 1, tr, l, r, V, sign);
        return (sign > 0 ? a >= b : a <= b) ? a : b;
    }

    // P[i] now (P[-1] = 0)
    S at(int i) {
        if (i < 0) return 0;
        if (i == m) return tot;
        return query(1, 0, m - 1, i, i, mxV, 1);  // @mx
        return query(1, 0, m - 1, i, i, mnV, -1);  // @no
    }

    // max (sign 1) / min (sign -1) of P[i] now over from <= i <= to, for -1 <= from <= to <= n - 1; V = mxV / mnV
    S best(int from, int to, const vector<S>& V, int sign) {
        S res = 0;
        bool any = false;
        auto take = [&](S v) {
            if (!any || (sign > 0 ? v > res : v < res)) res = v, any = true;
        };
        if (from < 0) take(0), from = 0;  // P[-1] = 0
        if (to == m) take(tot), to--;  // P[n - 1] = tot
        if (from <= to) take(query(1, 0, m - 1, from, to, V, sign));
        return res;
    }

    // P[0..m-1] now (pushes every tag down)
    void prefixes(int x, int tl, int tr, vector<S>& out) {
        if (tl == tr) {
            out.push_back(mxV[x]);  // @mx
            out.push_back(mnV[x]);  // @no
            return;
        }
        push(x);
        int tm = (tl + tr) / 2;
        prefixes(2 * x, tl, tm, out);
        prefixes(2 * x + 1, tm + 1, tr, out);
    }

    void addRange(int l, int r, S v) {
        if (v == 0) return;
        tot += v * (r - l + 1);
        if (l >= m) return;  // (only P[n - 1] moves)
        if ((v > 0) != (sgn > 0)) {  // the other sign: rebuild with flipped slopes, O(N)
            vector<S> P;
            prefixes(1, 0, m - 1, P);
            reset(P, -sgn);
        }
        heatUp(1, 0, m - 1, l, min(r, m - 1), v > 0 ? v : -v, -v * l);  // P[i] += v * (i - l + 1) on l..r
        if (r + 1 < m) heatUp(1, 0, m - 1, r + 1, m - 1, 0, v * (r - l + 1));  // and v * (r - l + 1) after r
    }

    // O(log^2 N) amortized -- a[i] += v for l <= i <= r, while your adds keep one sign; a switch of sign rebuilds, O(N)
    void rangeAdd(int l, int r, T v) { addRange(l, r, S(v)); }

    // O(log^2 N) amortized -- a[i] += v for every i, while your adds keep one sign; a switch of sign rebuilds, O(N)
    void addAll(T v) { addRange(0, n - 1, S(v)); }

    // O(logN) -- a[i]
    T pointGet(int i) { return T(at(i) - at(i - 1)); }

    // O(logN) -- a[l] + ... + a[r]
    S rangeSum(int l, int r) { return at(r) - at(l - 1); }

    // O(1) -- a[0] + ... + a[n - 1]
    S sumAll() const { return tot; }

    // O(logN) -- max over l <= i <= r of a[l] + ... + a[i]  // @mx
    S maxPrefixSum(int l, int r) { return best(l, r, mxV, 1) - at(l - 1); }  // @mx
  // @mx
    // O(1) -- max over i of a[0] + ... + a[i] (a non-empty prefix)  // @mx
    S maxPrefixSumStartingAtIdx0() { return best(0, n - 1, mxV, 1); }  // @mx
  // @mx
    // O(logN) -- min over l <= i <= r of a[i] + ... + a[r]  // @mx
    S minSuffixSum(int l, int r) { return at(r) - best(l - 1, r - 1, mxV, 1); }  // @mx
  // @mx
    // O(1) -- min over i of a[i] + ... + a[n - 1] (a non-empty suffix)  // @mx
    S minSuffixSumEndingAtLastIdx() { return tot - best(-1, n - 2, mxV, 1); }  // @mx
  // @b
    // O(logN) -- min over l <= i <= r of a[l] + ... + a[i]  // @mn
    S minPrefixSum(int l, int r) { return best(l, r, mnV, -1) - at(l - 1); }  // @mn
  // @mn
    // O(1) -- min over i of a[0] + ... + a[i] (a non-empty prefix)  // @mn
    S minPrefixSumStartingAtIdx0() { return best(0, n - 1, mnV, -1); }  // @mn
  // @mn
    // O(logN) -- max over l <= i <= r of a[i] + ... + a[r]  // @mn
    S maxSuffixSum(int l, int r) { return at(r) - best(l - 1, r - 1, mnV, -1); }  // @mn
  // @mn
    // O(1) -- max over i of a[i] + ... + a[n - 1] (a non-empty suffix)  // @mn
    S maxSuffixSumEndingAtLastIdx() { return tot - best(-1, n - 2, mnV, -1); }  // @mn

    // O(N) -- the whole array as it is now
    vector<T> getAll() {
        vector<S> P;
        if (m) prefixes(1, 0, m - 1, P);
        P.push_back(tot);
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = T(P[i] - (i ? P[i - 1] : S(0)));
        return out;
    }
};
'''

# ------------------------------------------------------------------------------------------------ 4: sqrt blocks

SQRT_PY = '''
# Best prefix / suffix sum of any range: max / min over l <= i <= r of a[l] + ... + a[i] or of a[i] + ... + a[r], with
# rangeAdd(l, r, v) and addAll(v), adds of any sign in any order (the kinetic prefix sum template is faster while your
# adds keep one sign).
# Why: an add of v to a[l..r] adds v * (i - l + 1) to each prefix sum P[i] on l..r and v * (r - l + 1) after r. The
# best prefix sum of a[l..r] is max(P[l..r]) - P[l - 1]; the min suffix sum is P[r] - max(P[l - 1..r - 1]) and the max
# one P[r] - min(P[l - 1..r - 1]) (P[-1] = 0), so max prefix and min suffix sums use the max side, min prefix and max
# suffix sums the min side. Blocks of about sqrt(N log N) prefix sums: each keeps base values Q, a pending slope bh and
# constant bc (P[i] = Q[i] + bh * (i + 1) + bc), and the hull of its points (i + 1, Q[i]). An add tags the blocks it
# covers whole and rebuilds the (at most two) it cuts; a query scans the cut blocks and binary searches the hulls of the
# whole ones. Values: any numbers (Python ints never overflow).


class SqrtPrefixSumHulls:
    __slots__ = ("n", "B", "Q", "bh", "bc", "gh", "up", "lo")  # @b
    __slots__ = ("n", "B", "Q", "bh", "bc", "gh", "up")  # @xo
    __slots__ = ("n", "B", "Q", "bh", "bc", "gh", "lo")  # @no

    # O(N)
    def __init__(self, arr):
        n = self.n = len(arr)
        self.B = B = max(1, isqrt(n * n.bit_length()))  # block length
        self.Q = Q = [0] * n
        s = 0
        for i, v in enumerate(arr):
            s += v
            Q[i] = s
        nb = (n + B - 1) // B
        self.bh = [0] * nb  # pending slope: every P[i] in the block is Q[i] + (bh + gh) * (i + 1) + bc
        self.bc = [0] * nb
        self.gh = 0  # the pending slope of every block (addAll)
        self.up = [None] * nb  # indices on each block's upper hull, left to right  # @mx
        self.lo = [None] * nb  # the same for the lower hull  # @mn
        for b in range(nb):
            self._hulls(b)

    def _hulls(self, b):  # rebuild block b's hulls from Q
        Q, B = self.Q, self.B
        rng = range(b * B, min(self.n, (b + 1) * B))
        for sign in (1, -1):  # @b
        for sign in (1,):  # @xo
        for sign in (-1,):  # @no
            h = []
            for i in rng:
                # drop the last point unless it's strictly above (upper) / below (lower) the line from the one before to i
                while len(h) >= 2 and sign * ((h[-1] - h[-2]) * (Q[i] - Q[h[-2]]) - (Q[h[-1]] - Q[h[-2]]) * (i - h[-2])) >= 0:
                    h.pop()
                h.append(i)
            if sign > 0:  # @b
                self.up[b] = h  # @b
            else:  # @b
                self.lo[b] = h  # @b
            self.up[b] = h  # @xo
            self.lo[b] = h  # @no

    def _flush(self, b):  # fold block b's pending slope and constant into Q
        h, c = self.bh[b], self.bc[b]
        if h or c:
            Q = self.Q
            for i in range(b * self.B, min(self.n, (b + 1) * self.B)):
                Q[i] += h * (i + 1) + c
            self.bh[b] = self.bc[b] = 0

    def _at(self, i):  # P[i] now (P[-1] = 0)
        if i < 0:
            return 0
        b = i // self.B
        return self.Q[i] + (self.bh[b] + self.gh) * (i + 1) + self.bc[b]

    def _best(self, b, sign):  # max (sign 1) / min (sign -1) of P[i] now over block b
        Q, d = self.Q, self.bh[b] + self.gh
        h = self.up[b] if sign > 0 else self.lo[b]  # @b
        h = self.up[b]  # @xo
        h = self.lo[b]  # @no
        lo, hi = 0, len(h) - 1
        while lo < hi:  # along the hull the value gets better, then stops: find where
            m = (lo + hi) // 2
            i, j = h[m], h[m + 1]
            if sign * (Q[j] - Q[i] + d * (j - i)) > 0:
                lo = m + 1
            else:
                hi = m
        i = h[lo]
        return Q[i] + d * (i + 1) + self.bc[b]

    def _rangeBest(self, lo, hi, sign):  # max / min of P[i] now over lo <= i <= hi, for -1 <= lo <= hi (P[-1] = 0)
        vals = [0] if lo < 0 else []
        lo = max(lo, 0)
        if lo <= hi:
            B = self.B
            bl, br = lo // B, hi // B
            if bl == br:
                vals += [self._at(i) for i in range(lo, hi + 1)]
            else:
                vals += [self._at(i) for i in range(lo, (bl + 1) * B)] + [self._at(i) for i in range(br * B, hi + 1)]
                vals += [self._best(b, sign) for b in range(bl + 1, br)]
        return max(vals) if sign > 0 else min(vals)

    def _add(self, l, r, v):
        if v == 0:
            return
        Q, B, bh, bc = self.Q, self.B, self.bh, self.bc
        bl, br = l // B, r // B
        for b in {bl, br}:  # the cut blocks: change Q itself, then rebuild their hulls
            self._flush(b)
            for i in range(max(l, b * B), min(self.n, (b + 1) * B)):
                Q[i] += v * (min(i, r) - l + 1)
            self._hulls(b)
        for b in range(bl + 1, br):  # covered whole: P[i] += v * (i + 1) - v * l
            bh[b] += v
            bc[b] -= v * l
        for b in range(br + 1, len(bh)):  # after r: P[i] += v * (r - l + 1)
            bc[b] += v * (r - l + 1)

    # O(sqrt(NlogN)) -- a[i] += v for l <= i <= r (any sign)
    def rangeAdd(self, l, r, v):
        self._add(l, r, v)

    # O(1) -- a[i] += v for every i (any sign)
    def addAll(self, v):
        self.gh += v

    # O(1) -- a[i]
    def pointGet(self, i):
        return self._at(i) - self._at(i - 1)

    # O(1) -- a[l] + ... + a[r]
    def rangeSum(self, l, r):
        return self._at(r) - self._at(l - 1)

    # O(1) -- a[0] + ... + a[n - 1]
    def sumAll(self):
        return self._at(self.n - 1)

    # O(sqrt(NlogN)) -- max over l <= i <= r of a[l] + ... + a[i]  # @mx
    def maxPrefixSum(self, l, r):  # @mx
        return self._rangeBest(l, r, 1) - self._at(l - 1)  # @mx
  # @mx
    # O(sqrt(NlogN)) -- max over i of a[0] + ... + a[i] (a non-empty prefix)  # @mx
    def maxPrefixSumStartingAtIdx0(self):  # @mx
        return self._rangeBest(0, self.n - 1, 1)  # @mx
  # @mx
    # O(sqrt(NlogN)) -- min over l <= i <= r of a[i] + ... + a[r]  # @mx
    def minSuffixSum(self, l, r):  # @mx
        return self._at(r) - self._rangeBest(l - 1, r - 1, 1)  # @mx
  # @mx
    # O(sqrt(NlogN)) -- min over i of a[i] + ... + a[n - 1] (a non-empty suffix)  # @mx
    def minSuffixSumEndingAtLastIdx(self):  # @mx
        return self._at(self.n - 1) - self._rangeBest(-1, self.n - 2, 1)  # @mx
  # @b
    # O(sqrt(NlogN)) -- min over l <= i <= r of a[l] + ... + a[i]  # @mn
    def minPrefixSum(self, l, r):  # @mn
        return self._rangeBest(l, r, -1) - self._at(l - 1)  # @mn
  # @mn
    # O(sqrt(NlogN)) -- min over i of a[0] + ... + a[i] (a non-empty prefix)  # @mn
    def minPrefixSumStartingAtIdx0(self):  # @mn
        return self._rangeBest(0, self.n - 1, -1)  # @mn
  # @mn
    # O(sqrt(NlogN)) -- max over l <= i <= r of a[i] + ... + a[r]  # @mn
    def maxSuffixSum(self, l, r):  # @mn
        return self._at(r) - self._rangeBest(l - 1, r - 1, -1)  # @mn
  # @mn
    # O(sqrt(NlogN)) -- max over i of a[i] + ... + a[n - 1] (a non-empty suffix)  # @mn
    def maxSuffixSumEndingAtLastIdx(self):  # @mn
        return self._at(self.n - 1) - self._rangeBest(-1, self.n - 2, -1)  # @mn

    # O(N) -- the whole array as it is now
    def getAll(self):
        P = [self._at(i) for i in range(self.n)]
        return [P[i] - (P[i - 1] if i else 0) for i in range(self.n)]
'''

SQRT_CPP = '''
// Best prefix / suffix sum of any range: max / min over l <= i <= r of a[l] + ... + a[i] or of a[i] + ... + a[r], with
// rangeAdd(l, r, v) and addAll(v), adds of any sign in any order (the kinetic prefix sum template is faster while your
// adds keep one sign).
// Why: an add of v to a[l..r] adds v * (i - l + 1) to each prefix sum P[i] on l..r and v * (r - l + 1) after r. The
// best prefix sum of a[l..r] is max(P[l..r]) - P[l - 1]; the min suffix sum is P[r] - max(P[l - 1..r - 1]) and the max
// one P[r] - min(P[l - 1..r - 1]) (P[-1] = 0), so max prefix and min suffix sums use the max side, min prefix and max
// suffix sums the min side. Blocks of about sqrt(N log N) prefix sums: each keeps base values Q, a pending slope bh and
// constant bc (P[i] = Q[i] + bh * (i + 1) + bc), and the hull of its points (i + 1, Q[i]). An add tags the blocks it
// covers whole and rebuilds the (at most two) it cuts; a query scans the cut blocks and binary searches the hulls of the
// whole ones. Each block's hull is stored in place: block b's upper hull is up[b * B .. b * B + upLen[b]). T: int, long
// long, ...; every sum is kept in S (long long for small T); hull tests use __int128.
template <typename T>
struct SqrtPrefixSumHulls {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    int n, B, nb;
    vector<S> Q, bh, bc;  // P[i] = Q[i] + (bh[b] + gh) * (i + 1) + bc[b] for i in block b
    S gh = 0;  // the pending slope of every block (addAll)
    vector<int> up, upLen;  // @mx
    vector<int> lo, loLen;  // @mn

    // O(N)
    explicit SqrtPrefixSumHulls(const vector<T>& a) : n((int)a.size()), Q(a.size()) {
        int bits = 0;
        while ((1 << bits) <= n) bits++;
        B = max(1, (int)sqrt((double)n * bits));  // block length
        nb = (n + B - 1) / B;
        S s = 0;
        for (int i = 0; i < n; i++) Q[i] = s += a[i];
        bh.assign(nb, 0), bc.assign(nb, 0);
        up.assign(n, 0), upLen.assign(nb, 0);  // @mx
        lo.assign(n, 0), loLen.assign(nb, 0);  // @mn
        for (int b = 0; b < nb; b++) hulls(b);
    }

    // block b's upper (sign 1) or lower (sign -1) hull of the points (i + 1, Q[i]), written to h from index b * B
    void hullOf(int b, int sign, vector<int>& h, vector<int>& len) {
        int start = b * B, k = start;
        for (int i = start; i < min(n, start + B); i++) {
            // drop the last point unless it's strictly above (upper) / below (lower) the line from the one before to i
            while (k - start >= 2) {
                int p = h[k - 2], q = h[k - 1];
                __int128 cr = (__int128)(q - p) * (Q[i] - Q[p]) - (__int128)(Q[q] - Q[p]) * (i - p);
                if (sign > 0 ? cr >= 0 : cr <= 0) k--;
                else break;
            }
            h[k++] = i;
        }
        len[b] = k - start;
    }

    void hulls(int b) {
        hullOf(b, 1, up, upLen);  // @mx
        hullOf(b, -1, lo, loLen);  // @mn
    }

    // fold block b's pending slope and constant into Q
    void flush(int b) {
        if (!bh[b] && !bc[b]) return;
        for (int i = b * B; i < min(n, (b + 1) * B); i++) Q[i] += bh[b] * (i + 1) + bc[b];
        bh[b] = bc[b] = 0;
    }

    S at(int i) const { return i < 0 ? S(0) : Q[i] + (bh[i / B] + gh) * (i + 1) + bc[i / B]; }  // P[i] now (P[-1] = 0)

    // max (sign 1) / min (sign -1) of P[i] now over block b
    S best(int b, int sign) const {
        const vector<int>& h = sign > 0 ? up : lo;  // @b
        const vector<int>& len = sign > 0 ? upLen : loLen;  // @b
        const vector<int>& h = up;  // @xo
        const vector<int>& len = upLen;  // @xo
        const vector<int>& h = lo;  // @no
        const vector<int>& len = loLen;  // @no
        int lo_ = b * B, hi_ = b * B + len[b] - 1;
        S d = bh[b] + gh;
        while (lo_ < hi_) {  // along the hull the value gets better, then stops: find where
            int m = (lo_ + hi_) / 2, i = h[m], j = h[m + 1];
            S gain = Q[j] - Q[i] + d * (j - i);
            if (sign > 0 ? gain > 0 : gain < 0) lo_ = m + 1;
            else hi_ = m;
        }
        return at(h[lo_]);
    }

    // max / min of P[i] now over from <= i <= to, for -1 <= from <= to (P[-1] = 0)
    S rangeBest(int from, int to, int sign) const {
        S res = at(to);
        auto take = [&](S v) {
            if (sign > 0 ? v > res : v < res) res = v;
        };
        if (from < 0) take(0), from = 0;
        if (from > to) return res;
        int bl = from / B, br = to / B;
        if (bl == br) {
            for (int i = from; i < to; i++) take(at(i));
            return res;
        }
        for (int i = from; i < (bl + 1) * B; i++) take(at(i));
        for (int b = bl + 1; b < br; b++) take(best(b, sign));
        for (int i = br * B; i < to; i++) take(at(i));
        return res;
    }

    // O(sqrt(NlogN)) -- a[i] += v for l <= i <= r (any sign)
    void rangeAdd(int l, int r, T v) {
        if (v == 0) return;
        S w = v;
        int bl = l / B, br = r / B;
        auto cut = [&](int b) {  // a cut block: change Q itself, then rebuild its hulls
            flush(b);
            for (int i = max(l, b * B); i < min(n, (b + 1) * B); i++) Q[i] += w * (min(i, r) - l + 1);
            hulls(b);
        };
        cut(bl);
        if (br != bl) cut(br);
        for (int b = bl + 1; b < br; b++) bh[b] += w, bc[b] -= w * l;  // covered whole: P[i] += v * (i + 1) - v * l
        for (int b = br + 1; b < nb; b++) bc[b] += w * (r - l + 1);  // after r: P[i] += v * (r - l + 1)
    }

    // O(1) -- a[i] += v for every i (any sign)
    void addAll(T v) { gh += v; }

    // O(1) -- a[i]
    T pointGet(int i) const { return T(at(i) - at(i - 1)); }

    // O(1) -- a[l] + ... + a[r]
    S rangeSum(int l, int r) const { return at(r) - at(l - 1); }

    // O(1) -- a[0] + ... + a[n - 1]
    S sumAll() const { return at(n - 1); }

    // O(sqrt(NlogN)) -- max over l <= i <= r of a[l] + ... + a[i]  // @mx
    S maxPrefixSum(int l, int r) const { return rangeBest(l, r, 1) - at(l - 1); }  // @mx
  // @mx
    // O(sqrt(NlogN)) -- max over i of a[0] + ... + a[i] (a non-empty prefix)  // @mx
    S maxPrefixSumStartingAtIdx0() const { return rangeBest(0, n - 1, 1); }  // @mx
  // @mx
    // O(sqrt(NlogN)) -- min over l <= i <= r of a[i] + ... + a[r]  // @mx
    S minSuffixSum(int l, int r) const { return at(r) - rangeBest(l - 1, r - 1, 1); }  // @mx
  // @mx
    // O(sqrt(NlogN)) -- min over i of a[i] + ... + a[n - 1] (a non-empty suffix)  // @mx
    S minSuffixSumEndingAtLastIdx() const { return at(n - 1) - rangeBest(-1, n - 2, 1); }  // @mx
  // @b
    // O(sqrt(NlogN)) -- min over l <= i <= r of a[l] + ... + a[i]  // @mn
    S minPrefixSum(int l, int r) const { return rangeBest(l, r, -1) - at(l - 1); }  // @mn
  // @mn
    // O(sqrt(NlogN)) -- min over i of a[0] + ... + a[i] (a non-empty prefix)  // @mn
    S minPrefixSumStartingAtIdx0() const { return rangeBest(0, n - 1, -1); }  // @mn
  // @mn
    // O(sqrt(NlogN)) -- max over l <= i <= r of a[i] + ... + a[r]  // @mn
    S maxSuffixSum(int l, int r) const { return at(r) - rangeBest(l - 1, r - 1, -1); }  // @mn
  // @mn
    // O(sqrt(NlogN)) -- max over i of a[i] + ... + a[n - 1] (a non-empty suffix)  // @mn
    S maxSuffixSumEndingAtLastIdx() const { return at(n - 1) - rangeBest(-1, n - 2, -1); }  // @mn

    // O(N) -- the whole array as it is now
    vector<T> getAll() const {
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = T(at(i) - at(i - 1));
        return out;
    }
};
'''

# ------------------------------------------------------------------------------------------------ headers

KIN_NOTE = ("† only while your adds keep one sign (all >= 0, or all <= 0; the tree starts set up for >= 0); each "
            "switch of sign rebuilds the whole tree, O(N), so signs that switch often make every add O(N) (use the hull "
            "bridge template then). The log^2(N) amortized bound is proven: a range add tilts the prefix sums with "
            "slopes rising left to right, so a node's winner only moves one way under adds that cover it, and an add on "
            "part of the array can undo that only in the O(log N) nodes it cuts. With only addAll it is O(N log N) in "
            "total over the whole run")

STRUCTS = {
    # key: (data structure type, class, py code, cpp code, layout, has rangeAdd, has range queries, build, costs, memory)
    "hull": dict(type="convex-hull", py=HULL_PY, cpp=HULL_CPP, layout="none", range_add=False, range_q=False, build="N",
                 cost=dict(addAll="1", idx0="log(N)", getAll="N", free=dict(pointGet="1", rangeSum="1", sumAll="1")),
                 node=lambda s: " ".join(f"{h}[1*N]" for h in s), other="P[1*N]",
                 note="the prefix sums as built, plus the upper / lower hull of the points (i + 1, P[i]) for i < n - 1; "
                      "addAll only moves the query direction"),
    "bridge": dict(type="hull-bridge-tree", py=BRIDGE_PY, cpp=BRIDGE_CPP, layout="pow2-iterative", range_add=True,
                   range_q=True, build="N",
                   cost=dict(addAll="1", rangeAdd="log^2(N)", rng="log^2(N)", idx0="log(N)", getAll="N",
                             free=dict(pointGet="log(N)", rangeSum="log(N)", sumAll="1")),
                   node=lambda s: "val[1*N] " + " ".join(f"{h}P[2*N] {h}Q[2*N] {h}VP[2*N] {h}VQ[2*N]" for h in s),
                   tags="base[2*N] step[2*N]", other="none",
                   note="per internal node and side: the bridge of its upper hull (two indices and their values); val: "
                        "the leaves; tags: a progression per internal node, shared by both sides; the whole sum is "
                        "kept apart"),
    "kinetic": dict(type="kinetic-seg-tree", py=KIN_PY, cpp=KIN_CPP, layout="4n-recursive", range_add=True,
                    range_q=True, build="N",
                    cost=dict(addAll="log^2(N) amortized †", rangeAdd="log^2(N) amortized †", rng="log(N)", idx0="1",
                              getAll="N", free=dict(pointGet="log(N)", rangeSum="log(N)", sumAll="1")),
                    node=lambda s: " ".join(f"{h}I[4*N] {h}V[4*N] {h}M[4*N]" for h in s), tags="heat[4*N] add[4*N]",
                    other="none", cnote=KIN_NOTE,
                    note="per node and per side: the winner's index, its prefix sum now, and its melt (the heat left "
                         "before a winner below changes); tags: pending heat and constant; the whole sum is kept "
                         "apart"),
    "sqrt": dict(type="sqrt", py=SQRT_PY, cpp=SQRT_CPP, layout="none", range_add=True, range_q=True, build="N",
                 cost=dict(addAll="1", rangeAdd="sqrt(NlogN)", rng="sqrt(NlogN)", idx0="sqrt(NlogN)", getAll="N",
                           free=dict(pointGet="1", rangeSum="1", sumAll="1")),
                 node=lambda s: "Q[1*N] " + " ".join(f"{h}[1*N]" for h in s),
                 tags="bh[1*sqrt(N/logN)] bc[1*sqrt(N/logN)]", other="none",
                 note="blocks of about sqrt(N log N) prefix sums, each with its hull and a pending slope and constant"),
}
SIDES = {"max": ["max"], "min": ["min"], "both": ["max", "min"]}
SIDE_OPS = {  # (whole-array queries, range queries) that one side answers
    "max": (("maxPrefixSumStartingAtIdx0", "minSuffixSumEndingAtLastIdx"), ("maxPrefixSum", "minSuffixSum")),
    "min": (("minPrefixSumStartingAtIdx0", "maxSuffixSumEndingAtLastIdx"), ("minPrefixSum", "maxSuffixSum")),
}
HULL_NAMES = {"hull": {"max": "up", "min": "lo"}, "bridge": {"max": "max", "min": "min"},
              "kinetic": {"max": "mx", "min": "mn"}, "sqrt": {"max": "up", "min": "lo"}}


def header(cm, key, variant):
    s = STRUCTS[key]
    cost = {"addAll": s["cost"]["addAll"], "getAll": s["cost"]["getAll"], **s["cost"]["free"]}
    for side in SIDES[variant]:
        whole, rng = SIDE_OPS[side]
        for op in whole:
            cost[op] = s["cost"]["idx0"]
        if s["range_q"]:
            for op in rng:
                cost[op] = s["cost"]["rng"]
    if s["range_add"]:
        cost["rangeAdd"] = s["cost"]["rangeAdd"]
    ops = sorted(cost)
    names = [HULL_NAMES[key][side] for side in SIDES[variant]]
    lines = [f"{cm} @operations: {' '.join(ops)}", f"{cm} @data-structure-type: {s['type']}", f"{cm} @complexities:"]
    lines += [f"{cm}   {op}: {cost[op]}" for op in ops] + [f"{cm}   build: {s['build']}"]
    if s.get("cnote"):
        lines.append(f"{cm}   note: {s['cnote']}")
    other = s["other"](names) if callable(s["other"]) else s["other"]
    note = s["note_py"] if cm == "#" and "note_py" in s else s["note"].replace("{h}", names[0])
    lines += [f"{cm} @memory:", f"{cm}   layout: {s['layout']}", f"{cm}   node: {s['node'](names)}",
              f"{cm}   tags: {s.get('tags', 'none')}", f"{cm}   other: {other}", f"{cm}   note: {note}"]
    return "\n".join(lines) + "\n", ops


def folder_name(ops, key):
    base = "-".join(o for o in ops if o not in FREE_OPS)  # (sumAll is left out of folder names, like getAll)
    return base + ("__" + STRUCTS[key]["type"] if key in ("kinetic", "sqrt") else "")  # (the bridge tree's name is bare)


def main():
    written = []
    for key, s in STRUCTS.items():
        for variant in SIDES:
            hpy, ops = header("#", key, variant)
            hcpp, _ = header("//", key, variant)
            folder = folder_name(ops, key)
            path = os.path.join(DIR, folder)
            os.makedirs(path, exist_ok=True)
            py = s["py"].replace("# __SIGN_DOC__", "\n".join("# " + l for l in SIGN_DOC.split("\n")))
            py = pick(py.replace("__SIDES__", SIDES_PY).replace("__CORE__", CORE_PY), variant)
            imports = "from math import isqrt\n\n\n" if key == "sqrt" else "\n"
            write_template(os.path.join(path, "template.py"), "\n" + hpy + imports + py.lstrip("\n"))
            cpp = s["cpp"].replace("// __SIGN_DOC__", "\n".join("// " + l for l in SIGN_DOC.split("\n")))
            cpp = pick(cpp.replace("__MEMBERS__", MEMBERS_CPP).replace("__SIDES__", SIDES_CPP).replace("__CORE__", CORE_CPP),
                       variant)
            write_template(os.path.join(path, "template.cpp"), PRELUDE + hcpp + cpp)
            written.append(folder)
    print("\n".join(written))


if __name__ == "__main__":
    main()
