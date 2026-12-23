"""kthSmallest(l, r, k) with point updates in O(log^2 N), offline: a seg tree over the compressed values (every value
the array ever holds, listed up front), each node with a Fenwick tree over the positions that ever hold one of its
values. kthSmallest walks down the value tree, counting the left child's positions in [l, r] at each step: log N levels
times an O(log N) count, instead of the O(log N log U) of a BIT of dynamic value trees.

    python3 gen_offline_order_stats.py

Four folders: value-seg-of-fenwicks-order-stats, -sums (sum Fenwicks: sumLtX, sumSmallestK, rangeSum, ...), -xor (xor
Fenwicks: xorLtX, ...) and -sums-xor. Lines in the code below end with a marker: @s (with sums), @x (with xor), @sx
(with sums or xor); unmarked lines go in all four. Then run `python3 format_long_lines.py
range-queries/value-seg-of-fenwicks` (from ultimate-template-tool) and `npm run gen:range-queries` (in site/).
"""
import os
import re
import textwrap

from gen_prefix_hulls import DIR, PRELUDE
from note_lang import write_template

PY = '''
# a[l..r] as a sorted multiset, with point assigns, offline. A seg tree over the values (every value the array ever
# holds, sorted: the initial ones and the ones listed for pointAssign); value node x keeps the sorted positions that
# ever hold one of its values, with a Fenwick tree over them counting the positions that hold one now. The k-th
# smallest of a[l..r] walks down from the root: the left child's positions in [l, r] (two binary searches and two
# Fenwick prefixes) say whether to go left, so a query is O(log N) levels of O(log N) work. A point assign changes one
# Fenwick entry in each node above the old value and above the new one. All indices 0-based, ranges inclusive.
# Offline: the constructor takes every (i, v) that a pointAssign will ever use (read every query first). For adds or
# chmax / chmin, work out the new value yourself and list that.

from bisect import bisect_left, bisect_right


class OfflineOrderStats:
    __slots__ = ("n", "vals", "size", "A", "start", "pos", "cnt")  # @NOSX
    __slots__ = ("n", "vals", "size", "A", "start", "pos", "cnt", "sm", "tot")  # @SO
    __slots__ = ("n", "vals", "size", "A", "start", "pos", "cnt", "xr")  # @XO
    __slots__ = ("n", "vals", "size", "A", "start", "pos", "cnt", "sm", "tot", "xr")  # @SX

    # O(N log N) -- arr: the initial array. updates: every (i, v) that pointAssign will ever be called with (any order,
    # repeats are fine); N in the costs is len(arr) + len(updates)
    def __init__(self, arr, updates):
        n = self.n = len(arr)
        vals = self.vals = sorted(set(arr).union(v for _, v in updates))  # every value a[i] ever holds
        idx = {v: k for k, v in enumerate(vals)}
        size = 1
        while size < len(vals):
            size *= 2
        self.size = size  # value node x: x = 1 is the root, children 2x and 2x + 1, leaf size + k holds vals[k]
        A = self.A = [idx[v] for v in arr]  # a[i] = vals[A[i]]
        lists = [[] for _ in range(2 * size)]  # each node's positions, sorted, distinct
        for i, k in sorted(set(enumerate(A)).union((i, idx[v]) for i, v in updates if 0 <= i < n)):
            x = k + size
            while x:
                L = lists[x]
                if not L or L[-1] != i:
                    L.append(i)
                x >>= 1
        start = self.start = [0] * (2 * size + 1)  # node x's positions are pos[start[x] .. start[x + 1] - 1]
        for x in range(2 * size):
            start[x + 1] = start[x] + len(lists[x])
        pos = self.pos = [p for L in lists for p in L]
        cnt = self.cnt = [0] * len(pos)  # per node, a Fenwick tree (1-indexed from start[x]) of how many hold a value
        sm = self.sm = [0] * len(pos)  # ... the sum of those values  # @s
        xr = self.xr = [0] * len(pos)  # ... the xor of those values  # @x
        self.tot = sum(arr)  # @s
        for i, k in enumerate(A):
            v = arr[i]  # @sx
            x = k + size
            while x:
                j = bisect_left(pos, i, start[x], start[x + 1])
                cnt[j] += 1
                sm[j] += v  # @s
                xr[j] ^= v  # @x
                x >>= 1
        for x in range(1, 2 * size):  # each node's raw entries -> a Fenwick tree, in O(its size)
            s, e = start[x], start[x + 1]
            for j in range(s, e):
                t = j - s + 1
                p = j + (t & -t)
                if p < e:
                    cnt[p] += cnt[j]
                    sm[p] += sm[j]  # @s
                    xr[p] ^= xr[j]  # @x

    # O(1) -- a[i]
    def pointGet(self, i):
        return self.vals[self.A[i]]

    # O(N) -- the whole array
    def getAll(self):
        return [self.vals[k] for k in self.A]

    # O(log^2(N)) -- a[i] = v; (i, v) must be one of the constructor's updates (or v == a[i]), else raises ValueError
    def pointAssign(self, i, v):
        vals, old = self.vals, self.A[i]
        k = bisect_left(vals, v)
        if k == old:
            return
        if k == len(vals) or vals[k] != v or not self._holds(k + self.size, i):
            raise ValueError("pointAssign: (i, v) was not listed in the constructor's updates")
        self._move(i, old, -1)
        self._move(i, k, 1)
        self.A[i] = k
        self.tot += v - vals[old]  # @s

    # O(log^2(N)) -- # of values < x in a[l..r]; needs 0 <= l <= r < n, else raises IndexError
    def countLtX(self, l, r, x):
        return self._below(l, r, bisect_left(self.vals, x), self.cnt)

    # O(log^2(N)) -- # of values <= x in a[l..r]; needs 0 <= l <= r < n, else raises IndexError
    def countLteX(self, l, r, x):
        return self._below(l, r, bisect_right(self.vals, x), self.cnt)

    # O(log^2(N)) -- # of values > x in a[l..r]; needs 0 <= l <= r < n, else raises IndexError
    def countGtX(self, l, r, x):
        return r - l + 1 - self.countLteX(l, r, x)

    # O(log^2(N)) -- # of values >= x in a[l..r]; needs 0 <= l <= r < n, else raises IndexError
    def countGteX(self, l, r, x):
        return r - l + 1 - self.countLtX(l, r, x)

    # O(log^2(N)) -- # of i in [l, r] with lowVal <= a[i] <= highVal (0 if lowVal > highVal); needs 0 <= l <= r < n,
    # else raises IndexError
    def countInValRange(self, l, r, lowVal, highVal):
        if lowVal > highVal:
            return 0
        vals = self.vals
        return self._below(l, r, bisect_right(vals, highVal), self.cnt) - self._below(l, r, bisect_left(vals, lowVal), self.cnt)

    # O(logN) -- # of i in [l, r] with a[i] == x; needs 0 <= l <= r < n, else raises IndexError
    def countOccurrences(self, l, r, x):
        k = bisect_left(self.vals, x)
        if k == len(self.vals) or self.vals[k] != x:
            return 0
        return self._in(self.cnt, k + self.size, l, r)

    # O(log^2(N)) -- the k-th smallest of a[l..r] (k = 1 is the min); needs 0 <= l <= r < n and 1 <= k <= r - l + 1,
    # else raises IndexError
    def kthSmallest(self, l, r, k):
        if not 1 <= k <= r - l + 1:
            raise IndexError("kthSmallest: needs 1 <= k <= r - l + 1")
        return self.vals[self._kth(l, r, k)]

    # O(log^2(N)) -- min of a[l..r]; needs 0 <= l <= r < n, else raises IndexError
    def rangeMin(self, l, r):
        return self.kthSmallest(l, r, 1)

    # O(log^2(N)) -- max of a[l..r]; needs 0 <= l <= r < n, else raises IndexError
    def rangeMax(self, l, r):
        return self.kthSmallest(l, r, r - l + 1)

    # O(log^2(N)) -- min of the whole array; needs n >= 1, else raises IndexError
    def minAll(self):
        return self.kthSmallest(0, self.n - 1, 1)

    # O(log^2(N)) -- max of the whole array; needs n >= 1, else raises IndexError
    def maxAll(self):
        return self.kthSmallest(0, self.n - 1, self.n)

    # O(log^2(N)) -- smallest value >= x in a[l..r]; None if there is none; needs 0 <= l <= r < n, else raises IndexError
    def smallestGteX(self, l, r, x):
        c = self.countLtX(l, r, x)
        return None if c == r - l + 1 else self.vals[self._kth(l, r, c + 1)]

    # O(log^2(N)) -- smallest value > x in a[l..r]; None if there is none; needs 0 <= l <= r < n, else raises IndexError
    def smallestGtX(self, l, r, x):
        c = self.countLteX(l, r, x)
        return None if c == r - l + 1 else self.vals[self._kth(l, r, c + 1)]

    # O(log^2(N)) -- largest value <= x in a[l..r]; None if there is none; needs 0 <= l <= r < n, else raises IndexError
    def largestLteX(self, l, r, x):
        c = self.countLteX(l, r, x)
        return None if c == 0 else self.vals[self._kth(l, r, c)]

    # O(log^2(N)) -- largest value < x in a[l..r]; None if there is none; needs 0 <= l <= r < n, else raises IndexError
    def largestLtX(self, l, r, x):
        c = self.countLtX(l, r, x)
        return None if c == 0 else self.vals[self._kth(l, r, c)]
  # @s
    # O(logN) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else raises IndexError  # @s
    def rangeSum(self, l, r):  # @s
        return self._in(self.sm, 1, l, r)  # (the root holds every position)  # @s
  # @s
    # O(1) -- a[0] + ... + a[n - 1]  # @s
    def sumAll(self):  # @s
        return self.tot  # @s
  # @s
    # O(log^2(N)) -- sum of the values < x in a[l..r]; needs 0 <= l <= r < n, else raises IndexError  # @s
    def sumLtX(self, l, r, x):  # @s
        return self._below(l, r, bisect_left(self.vals, x), self.sm)  # @s
  # @s
    # O(log^2(N)) -- sum of the values <= x in a[l..r]; needs 0 <= l <= r < n, else raises IndexError  # @s
    def sumLteX(self, l, r, x):  # @s
        return self._below(l, r, bisect_right(self.vals, x), self.sm)  # @s
  # @s
    # O(log^2(N)) -- sum of the values > x in a[l..r]; needs 0 <= l <= r < n, else raises IndexError  # @s
    def sumGtX(self, l, r, x):  # @s
        return self.rangeSum(l, r) - self.sumLteX(l, r, x)  # @s
  # @s
    # O(log^2(N)) -- sum of the values >= x in a[l..r]; needs 0 <= l <= r < n, else raises IndexError  # @s
    def sumGteX(self, l, r, x):  # @s
        return self.rangeSum(l, r) - self.sumLtX(l, r, x)  # @s
  # @s
    # O(log^2(N)) -- sum of the a[i] in [l, r] with lowVal <= a[i] <= highVal (0 if lowVal > highVal); needs  # @s
    # 0 <= l <= r < n, else raises IndexError  # @s
    def sumInValRange(self, l, r, lowVal, highVal):  # @s
        if lowVal > highVal:  # @s
            return 0  # @s
        vals = self.vals  # @s
        return self._below(l, r, bisect_right(vals, highVal), self.sm) - self._below(l, r, bisect_left(vals, lowVal), self.sm)  # @s
  # @s
    # O(log^2(N)) -- sum of |a[i] - x| over i in [l, r]; needs 0 <= l <= r < n, else raises IndexError  # @s
    def sumAbsDiffToX(self, l, r, x):  # @s
        c, s = self.countLtX(l, r, x), self.sumLtX(l, r, x)  # @s
        return x * c - s + (self.rangeSum(l, r) - s) - x * (r - l + 1 - c)  # @s
  # @s
    # O(log^2(N)) -- sum of the k smallest values in a[l..r]; needs 0 <= l <= r < n and 0 <= k <= r - l + 1, else  # @s
    # raises IndexError  # @s
    def sumSmallestK(self, l, r, k):  # @s
        if not 0 <= k <= r - l + 1:  # @s
            raise IndexError("sumSmallestK: needs 0 <= k <= r - l + 1")  # @s
        return self._first(l, r, k)  # @s
  # @s
    # O(log^2(N)) -- sum of the k largest values in a[l..r]; needs 0 <= l <= r < n and 0 <= k <= r - l + 1, else  # @s
    # raises IndexError  # @s
    def sumLargestK(self, l, r, k):  # @s
        if not 0 <= k <= r - l + 1:  # @s
            raise IndexError("sumLargestK: needs 0 <= k <= r - l + 1")  # @s
        return self._in(self.sm, 1, l, r) - self._first(l, r, r - l + 1 - k)  # @s
  # @s
    # O(log^2(N)) -- sum of the kFrom-th..kTo-th smallest values of a[l..r] (1-indexed, inclusive); needs  # @s
    # 0 <= l <= r < n and 1 <= kFrom <= kTo <= r - l + 1, else raises IndexError  # @s
    def sumKthSmallestRange(self, l, r, kFrom, kTo):  # @s
        if not 1 <= kFrom <= kTo <= r - l + 1:  # @s
            raise IndexError("sumKthSmallestRange: needs 1 <= kFrom <= kTo <= r - l + 1")  # @s
        return self._first(l, r, kTo) - self._first(l, r, kFrom - 1)  # @s
  # @s
    # O(log^2(N)) -- sum of the kFrom-th..kTo-th largest values of a[l..r] (1-indexed, inclusive; (1, 3) = the 3  # @s
    # largest); needs 0 <= l <= r < n and 1 <= kFrom <= kTo <= r - l + 1, else raises IndexError  # @s
    def sumKthLargestRange(self, l, r, kFrom, kTo):  # @s
        m = r - l + 1  # @s
        if not 1 <= kFrom <= kTo <= m:  # @s
            raise IndexError("sumKthLargestRange: needs 1 <= kFrom <= kTo <= r - l + 1")  # @s
        return self._first(l, r, m - kFrom + 1) - self._first(l, r, m - kTo)  # @s
  # @x
    # O(log^2(N)) -- xor of the values < x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n,  # @x
    # else raises IndexError  # @x
    def xorLtX(self, l, r, x):  # @x
        return self._belowX(l, r, bisect_left(self.vals, x))  # @x
  # @x
    # O(log^2(N)) -- xor of the values <= x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n,  # @x
    # else raises IndexError  # @x
    def xorLteX(self, l, r, x):  # @x
        return self._belowX(l, r, bisect_right(self.vals, x))  # @x
  # @x
    # O(log^2(N)) -- xor of the values > x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n,  # @x
    # else raises IndexError  # @x
    def xorGtX(self, l, r, x):  # @x
        return self._inX(1, l, r) ^ self.xorLteX(l, r, x)  # @x
  # @x
    # O(log^2(N)) -- xor of the values >= x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n,  # @x
    # else raises IndexError  # @x
    def xorGteX(self, l, r, x):  # @x
        return self._inX(1, l, r) ^ self.xorLtX(l, r, x)  # @x
  # @x
    # O(log^2(N)) -- xor of the a[i] in [l, r] with lowVal <= a[i] <= highVal (copies count); 0 if there are none or  # @x
    # lowVal > highVal; needs 0 <= l <= r < n, else raises IndexError  # @x
    def xorInValRange(self, l, r, lowVal, highVal):  # @x
        if lowVal > highVal:  # @x
            return 0  # @x
        vals = self.vals  # @x
        return self._belowX(l, r, bisect_right(vals, highVal)) ^ self._belowX(l, r, bisect_left(vals, lowVal))  # @x

    def _holds(self, x, i):  # is position i one of node x's?
        j = bisect_left(self.pos, i, self.start[x], self.start[x + 1])
        return j < self.start[x + 1] and self.pos[j] == i

    def _move(self, i, k, d):  # position i stops (d = -1) or starts (d = 1) holding vals[k]
        pos, start, cnt = self.pos, self.start, self.cnt
        sm = self.sm  # @s
        xr = self.xr  # @x
        v = self.vals[k]  # @sx
        x = k + self.size
        while x:
            s, e = start[x], start[x + 1]
            t = bisect_left(pos, i, s, e) - s + 1
            while s + t - 1 < e:
                cnt[s + t - 1] += d
                sm[s + t - 1] += d * v  # @s
                xr[s + t - 1] ^= v  # @x
                t += t & -t
            x >>= 1

    def _span(self, x, l, r):  # node x's start, and how many of its positions are < l and <= r
        s, e = self.start[x], self.start[x + 1]
        return s, bisect_left(self.pos, l, s, e) - s, bisect_right(self.pos, r, s, e) - s

    @staticmethod
    def _pre(f, s, t):  # the first t entries of the Fenwick tree at f[s..], added up
        res = 0
        while t:
            res += f[s + t - 1]
            t &= t - 1
        return res
  # @x
    @staticmethod  # @x
    def _preX(f, s, t):  # the first t entries of the Fenwick tree at f[s..], xored  # @x
        res = 0  # @x
        while t:  # @x
            res ^= f[s + t - 1]  # @x
            t &= t - 1  # @x
        return res  # @x

    def _in(self, f, x, l, r):  # node x's Fenwick f over its positions in [l, r]
        s, a, b = self._span(x, l, r)
        return self._pre(f, s, b) - self._pre(f, s, a)
  # @x
    def _inX(self, x, l, r):  # the xor of node x's values at positions in [l, r]  # @x
        s, a, b = self._span(x, l, r)  # @x
        return self._preX(self.xr, s, b) ^ self._preX(self.xr, s, a)  # @x

    def _nodes(self, m):  # the O(log N) value nodes covering the value indices 0..m-1
        out, lo, hi = [], self.size, self.size + m
        while lo < hi:
            if lo & 1:
                out.append(lo)
                lo += 1
            if hi & 1:
                hi -= 1
                out.append(hi)
            lo >>= 1
            hi >>= 1
        return out

    def _below(self, l, r, m, f):  # Fenwick f added up over a[l..r]'s values with index < m
        return sum(self._in(f, x, l, r) for x in self._nodes(m))
  # @x
    def _belowX(self, l, r, m):  # the xor of a[l..r]'s values with index < m  # @x
        res = 0  # @x
        for x in self._nodes(m):  # @x
            res ^= self._inX(x, l, r)  # @x
        return res  # @x

    def _kth(self, l, r, k):  # the index (into vals) of the k-th smallest of a[l..r]
        x, size, cnt = 1, self.size, self.cnt
        while x < size:
            s, a, b = self._span(2 * x, l, r)
            c = self._pre(cnt, s, b) - self._pre(cnt, s, a)  # how many of a[l..r] are in the left half
            if k <= c:
                x = 2 * x
            else:
                k -= c
                x = 2 * x + 1
        return x - size
  # @s
    def _first(self, l, r, k):  # the sum of the k smallest of a[l..r]  # @s
        if k == 0:  # @s
            return 0  # @s
        x, size, cnt, sm, res = 1, self.size, self.cnt, self.sm, 0  # @s
        while x < size:  # @s
            s, a, b = self._span(2 * x, l, r)  # @s
            c = self._pre(cnt, s, b) - self._pre(cnt, s, a)  # @s
            if k <= c:  # @s
                x = 2 * x  # @s
            else:  # @s
                res += self._pre(sm, s, b) - self._pre(sm, s, a)  # the whole left half is among them  # @s
                k -= c  # @s
                x = 2 * x + 1  # @s
        return res + k * self.vals[x - size]  # @s
'''

CPP = '''
// a[l..r] as a sorted multiset, with point assigns, offline. A seg tree over the values (every value the array ever
// holds, sorted: the initial ones and the ones listed for pointAssign); value node x keeps the sorted positions that
// ever hold one of its values, with a Fenwick tree over them counting the positions that hold one now. The k-th
// smallest of a[l..r] walks down from the root: the left child's positions in [l, r] (two binary searches and two
// Fenwick prefixes) say whether to go left, so a query is O(log N) levels of O(log N) work. A point assign changes one
// Fenwick entry in each node above the old value and above the new one. All indices 0-based, ranges inclusive.
// Offline: the constructor takes every (i, v) that a pointAssign will ever use (read every query first). For adds or
// chmax / chmin, work out the new value yourself and list that.
// T: int, long long, ...  // @NOS
// T: int, long long, ...; sums are kept in S (long long for small T).  // @s
template <typename T>
struct OfflineOrderStats {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;  // @s
    int n, size = 1;  // value node x: x = 1 is the root, children 2x and 2x + 1, leaf size + k holds vals[k]
    vector<T> vals;  // every value a[i] ever holds, sorted, distinct
    vector<int> A;  // a[i] = vals[A[i]]
    vector<int> start, pos;  // node x's positions (sorted, distinct) are pos[start[x] .. start[x + 1] - 1]
    vector<int> cnt;  // per node, a Fenwick tree (1-indexed from start[x]) of how many hold a value now ...
    vector<S> sm;  // ... the sum of those values  // @s
    vector<T> xr;  // ... the xor of those values  // @x
    S tot = 0;  // a[0] + ... + a[n - 1]  // @s

    // O(N log N) -- arr: the initial array. updates: every (i, v) that pointAssign will ever be called with (any order,
    // repeats are fine); N in the costs is arr.size() + updates.size()
    OfflineOrderStats(const vector<T>& arr, const vector<pair<int, T>>& updates) : n((int)arr.size()), vals(arr), A(n) {
        for (auto& [i, v] : updates) vals.push_back(v);
        sort(vals.begin(), vals.end());
        vals.erase(unique(vals.begin(), vals.end()), vals.end());
        while (size < (int)vals.size()) size *= 2;
        auto idx = [&](T v) { return int(lower_bound(vals.begin(), vals.end(), v) - vals.begin()); };
        vector<pair<int, int>> occ;  // (position, value index) for every value a position ever holds
        for (int i = 0; i < n; i++) A[i] = idx(arr[i]), occ.push_back({i, A[i]});
        for (auto& [i, v] : updates)
            if (0 <= i && i < n) occ.push_back({i, idx(v)});
        sort(occ.begin(), occ.end());
        occ.erase(unique(occ.begin(), occ.end()), occ.end());
        start.assign(2 * size + 1, 0);
        vector<int> last(2 * size, -1);  // the last position added to each node (positions come in order)
        for (auto [i, k] : occ)
            for (int x = k + size; x; x >>= 1)
                if (last[x] != i) last[x] = i, start[x + 1]++;
        for (int x = 0; x < 2 * size; x++) start[x + 1] += start[x];
        pos.resize(start[2 * size]);
        vector<int> fill(start.begin(), start.end() - 1);
        last.assign(2 * size, -1);
        for (auto [i, k] : occ)
            for (int x = k + size; x; x >>= 1)
                if (last[x] != i) last[x] = i, pos[fill[x]++] = i;
        cnt.assign(pos.size(), 0);
        sm.assign(pos.size(), 0);  // @s
        xr.assign(pos.size(), 0);  // @x
        for (int i = 0; i < n; i++) {
            tot += arr[i];  // @s
            for (int x = A[i] + size; x; x >>= 1) {
                int j = int(lower_bound(pos.begin() + start[x], pos.begin() + start[x + 1], i) - pos.begin());
                cnt[j]++;
                sm[j] += arr[i];  // @s
                xr[j] ^= arr[i];  // @x
            }
        }
        for (int x = 1; x < 2 * size; x++)  // each node's raw entries -> a Fenwick tree, in O(its size)
            for (int j = start[x], e = start[x + 1]; j < e; j++) {
                int t = j - start[x] + 1, p = j + (t & -t);
                if (p < e) {
                    cnt[p] += cnt[j];
                    sm[p] += sm[j];  // @s
                    xr[p] ^= xr[j];  // @x
                }
            }
    }

    // O(1) -- a[i]
    T pointGet(long long i) const {
        return vals[A[i]];
    }

    // O(N) -- the whole array
    vector<T> getAll() const {
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = vals[A[i]];
        return out;
    }

    // O(log^2(N)) -- a[i] = v; (i, v) must be one of the constructor's updates (or v == a[i]), else throws
    // invalid_argument
    void pointAssign(long long i, T v) {
        int old = A[i], k = int(lower_bound(vals.begin(), vals.end(), v) - vals.begin());
        if (k == old) return;
        if (k == (int)vals.size() || vals[k] != v || !holds(k + size, (int)i))
            throw invalid_argument("pointAssign: (i, v) was not listed in the constructor's updates");
        tot += S(v) - vals[old];  // @s
        move((int)i, old, -1), move((int)i, k, 1), A[i] = k;
    }

    // O(log^2(N)) -- # of values < x in a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    long long countLtX(long long l, long long r, T x) const {
        return below(l, r, lowerIdx(x), cnt);
    }

    // O(log^2(N)) -- # of values <= x in a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    long long countLteX(long long l, long long r, T x) const {
        return below(l, r, upperIdx(x), cnt);
    }

    // O(log^2(N)) -- # of values > x in a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    long long countGtX(long long l, long long r, T x) const { return r - l + 1 - countLteX(l, r, x); }

    // O(log^2(N)) -- # of values >= x in a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    long long countGteX(long long l, long long r, T x) const { return r - l + 1 - countLtX(l, r, x); }

    // O(log^2(N)) -- # of i in [l, r] with lowVal <= a[i] <= highVal (0 if lowVal > highVal); needs 0 <= l <= r < n,
    // else throws out_of_range
    long long countInValRange(long long l, long long r, T lowVal, T highVal) const {
        if (lowVal > highVal) return 0;
        return below(l, r, upperIdx(highVal), cnt) - below(l, r, lowerIdx(lowVal), cnt);
    }

    // O(logN) -- # of i in [l, r] with a[i] == x; needs 0 <= l <= r < n, else throws out_of_range
    long long countOccurrences(long long l, long long r, T x) const {
        int k = lowerIdx(x);
        if (k == (int)vals.size() || vals[k] != x) return 0;
        return in(cnt, k + size, l, r);
    }

    // O(log^2(N)) -- the k-th smallest of a[l..r] (k = 1 is the min); needs 0 <= l <= r < n and 1 <= k <= r - l + 1,
    // else throws out_of_range
    T kthSmallest(long long l, long long r, long long k) const {
        if (k < 1 || k > r - l + 1) throw out_of_range("kthSmallest: needs 1 <= k <= r - l + 1");
        return vals[kth(l, r, k)];
    }

    // O(log^2(N)) -- min of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    T rangeMin(long long l, long long r) const { return kthSmallest(l, r, 1); }

    // O(log^2(N)) -- max of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    T rangeMax(long long l, long long r) const { return kthSmallest(l, r, r - l + 1); }

    // O(log^2(N)) -- min of the whole array; needs n >= 1, else throws out_of_range
    T minAll() const { return kthSmallest(0, n - 1, 1); }

    // O(log^2(N)) -- max of the whole array; needs n >= 1, else throws out_of_range
    T maxAll() const { return kthSmallest(0, n - 1, n); }

    // O(log^2(N)) -- smallest value >= x in a[l..r], or nullopt; needs 0 <= l <= r < n, else throws out_of_range
    optional<T> smallestGteX(long long l, long long r, T x) const {
        long long c = countLtX(l, r, x);
        if (c == r - l + 1) return nullopt;
        return vals[kth(l, r, c + 1)];
    }

    // O(log^2(N)) -- smallest value > x in a[l..r], or nullopt; needs 0 <= l <= r < n, else throws out_of_range
    optional<T> smallestGtX(long long l, long long r, T x) const {
        long long c = countLteX(l, r, x);
        if (c == r - l + 1) return nullopt;
        return vals[kth(l, r, c + 1)];
    }

    // O(log^2(N)) -- largest value <= x in a[l..r], or nullopt; needs 0 <= l <= r < n, else throws out_of_range
    optional<T> largestLteX(long long l, long long r, T x) const {
        long long c = countLteX(l, r, x);
        if (c == 0) return nullopt;
        return vals[kth(l, r, c)];
    }

    // O(log^2(N)) -- largest value < x in a[l..r], or nullopt; needs 0 <= l <= r < n, else throws out_of_range
    optional<T> largestLtX(long long l, long long r, T x) const {
        long long c = countLtX(l, r, x);
        if (c == 0) return nullopt;
        return vals[kth(l, r, c)];
    }
  // @s
    // O(logN) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range  // @s
    S rangeSum(long long l, long long r) const {  // @s
        return in(sm, 1, l, r);  // (the root holds every position)  // @s
    }  // @s
  // @s
    // O(1) -- a[0] + ... + a[n - 1]  // @s
    S sumAll() const { return tot; }  // @s
  // @s
    // O(log^2(N)) -- sum of the values < x in a[l..r]; needs 0 <= l <= r < n, else throws out_of_range  // @s
    S sumLtX(long long l, long long r, T x) const {  // @s
        return below(l, r, lowerIdx(x), sm);  // @s
    }  // @s
  // @s
    // O(log^2(N)) -- sum of the values <= x in a[l..r]; needs 0 <= l <= r < n, else throws out_of_range  // @s
    S sumLteX(long long l, long long r, T x) const {  // @s
        return below(l, r, upperIdx(x), sm);  // @s
    }  // @s
  // @s
    // O(log^2(N)) -- sum of the values > x in a[l..r]; needs 0 <= l <= r < n, else throws out_of_range  // @s
    S sumGtX(long long l, long long r, T x) const { return rangeSum(l, r) - sumLteX(l, r, x); }  // @s
  // @s
    // O(log^2(N)) -- sum of the values >= x in a[l..r]; needs 0 <= l <= r < n, else throws out_of_range  // @s
    S sumGteX(long long l, long long r, T x) const { return rangeSum(l, r) - sumLtX(l, r, x); }  // @s
  // @s
    // O(log^2(N)) -- sum of the a[i] in [l, r] with lowVal <= a[i] <= highVal (0 if lowVal > highVal); needs  // @s
    // 0 <= l <= r < n, else throws out_of_range  // @s
    S sumInValRange(long long l, long long r, T lowVal, T highVal) const {  // @s
        if (lowVal > highVal) return 0;  // @s
        return below(l, r, upperIdx(highVal), sm) - below(l, r, lowerIdx(lowVal), sm);  // @s
    }  // @s
  // @s
    // O(log^2(N)) -- sum of |a[i] - x| over i in [l, r]; needs 0 <= l <= r < n, else throws out_of_range  // @s
    S sumAbsDiffToX(long long l, long long r, T x) const {  // @s
        long long c = countLtX(l, r, x);  // @s
        S s = sumLtX(l, r, x);  // @s
        return S(x) * c - s + (rangeSum(l, r) - s) - S(x) * (r - l + 1 - c);  // @s
    }  // @s
  // @s
    // O(log^2(N)) -- sum of the k smallest values in a[l..r]; needs 0 <= l <= r < n and 0 <= k <= r - l + 1, else  // @s
    // throws out_of_range  // @s
    S sumSmallestK(long long l, long long r, long long k) const {  // @s
        if (k < 0 || k > r - l + 1) throw out_of_range("sumSmallestK: needs 0 <= k <= r - l + 1");  // @s
        return first(l, r, k);  // @s
    }  // @s
  // @s
    // O(log^2(N)) -- sum of the k largest values in a[l..r]; needs 0 <= l <= r < n and 0 <= k <= r - l + 1, else  // @s
    // throws out_of_range  // @s
    S sumLargestK(long long l, long long r, long long k) const {  // @s
        if (k < 0 || k > r - l + 1) throw out_of_range("sumLargestK: needs 0 <= k <= r - l + 1");  // @s
        return in(sm, 1, l, r) - first(l, r, r - l + 1 - k);  // @s
    }  // @s
  // @s
    // O(log^2(N)) -- sum of the kFrom-th..kTo-th smallest values of a[l..r] (1-indexed, inclusive); needs  // @s
    // 0 <= l <= r < n and 1 <= kFrom <= kTo <= r - l + 1, else throws out_of_range  // @s
    S sumKthSmallestRange(long long l, long long r, long long kFrom, long long kTo) const {  // @s
        if (kFrom < 1 || kFrom > kTo || kTo > r - l + 1)  // @s
            throw out_of_range("sumKthSmallestRange: needs 1 <= kFrom <= kTo <= r - l + 1");  // @s
        return first(l, r, kTo) - first(l, r, kFrom - 1);  // @s
    }  // @s
  // @s
    // O(log^2(N)) -- sum of the kFrom-th..kTo-th largest values of a[l..r] (1-indexed, inclusive; (1, 3) = the 3  // @s
    // largest); needs 0 <= l <= r < n and 1 <= kFrom <= kTo <= r - l + 1, else throws out_of_range  // @s
    S sumKthLargestRange(long long l, long long r, long long kFrom, long long kTo) const {  // @s
        long long m = r - l + 1;  // @s
        if (kFrom < 1 || kFrom > kTo || kTo > m) throw out_of_range("sumKthLargestRange: needs 1 <= kFrom <= kTo <= r - l + 1");  // @s
        return first(l, r, m - kFrom + 1) - first(l, r, m - kTo);  // @s
    }  // @s
  // @x
    // O(log^2(N)) -- xor of the values < x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n,  // @x
    // else throws out_of_range  // @x
    T xorLtX(long long l, long long r, T x) const {  // @x
        return belowX(l, r, lowerIdx(x));  // @x
    }  // @x
  // @x
    // O(log^2(N)) -- xor of the values <= x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n,  // @x
    // else throws out_of_range  // @x
    T xorLteX(long long l, long long r, T x) const {  // @x
        return belowX(l, r, upperIdx(x));  // @x
    }  // @x
  // @x
    // O(log^2(N)) -- xor of the values > x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n,  // @x
    // else throws out_of_range  // @x
    T xorGtX(long long l, long long r, T x) const { return T(xorLteX(l, r, x) ^ inX(1, l, r)); }  // @x
  // @x
    // O(log^2(N)) -- xor of the values >= x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n,  // @x
    // else throws out_of_range  // @x
    T xorGteX(long long l, long long r, T x) const { return T(xorLtX(l, r, x) ^ inX(1, l, r)); }  // @x
  // @x
    // O(log^2(N)) -- xor of the a[i] in [l, r] with lowVal <= a[i] <= highVal (copies count); 0 if there are none or  // @x
    // lowVal > highVal; needs 0 <= l <= r < n, else throws out_of_range  // @x
    T xorInValRange(long long l, long long r, T lowVal, T highVal) const {  // @x
        if (lowVal > highVal) return T(0);  // @x
        return T(belowX(l, r, upperIdx(highVal)) ^ belowX(l, r, lowerIdx(lowVal)));  // @x
    }  // @x

    int lowerIdx(T x) const { return int(lower_bound(vals.begin(), vals.end(), x) - vals.begin()); }  // # of values < x
    int upperIdx(T x) const { return int(upper_bound(vals.begin(), vals.end(), x) - vals.begin()); }  // # of values <= x

    // is position i one of node x's?
    bool holds(int x, int i) const {
        auto e = pos.begin() + start[x + 1], it = lower_bound(pos.begin() + start[x], e, i);
        return it != e && *it == i;
    }

    // position i stops (d = -1) or starts (d = 1) holding vals[k]
    void move(int i, int k, int d) {
        for (int x = k + size; x; x >>= 1) {
            int s = start[x], e = start[x + 1];
            int t = int(lower_bound(pos.begin() + s, pos.begin() + e, i) - pos.begin()) - s + 1;
            for (; s + t - 1 < e; t += t & -t) {
                cnt[s + t - 1] += d;
                sm[s + t - 1] += S(d) * vals[k];  // @s
                xr[s + t - 1] ^= vals[k];  // @x
            }
        }
    }

    // how many of node x's positions are < l and <= r
    pair<int, int> span(int x, long long l, long long r) const {
        auto b = pos.begin() + start[x], e = pos.begin() + start[x + 1];
        return {int(lower_bound(b, e, l) - b), int(upper_bound(b, e, r) - b)};
    }

    // the first t entries of the Fenwick tree at f[s..], added up
    template <class V>
    static V pre(const vector<V>& f, int s, int t) {
        V res = 0;
        for (; t; t &= t - 1) res += f[s + t - 1];
        return res;
    }
  // @x
    // the first t entries of the Fenwick tree at xr[s..], xored  // @x
    T preX(int s, int t) const {  // @x
        T res = 0;  // @x
        for (; t; t &= t - 1) res ^= xr[s + t - 1];  // @x
        return res;  // @x
    }  // @x

    // node x's Fenwick f over its positions in [l, r]
    template <class V>
    V in(const vector<V>& f, int x, long long l, long long r) const {
        auto [a, b] = span(x, l, r);
        return pre(f, start[x], b) - pre(f, start[x], a);
    }
  // @x
    // the xor of node x's values at positions in [l, r]  // @x
    T inX(int x, long long l, long long r) const {  // @x
        auto [a, b] = span(x, l, r);  // @x
        return T(preX(start[x], b) ^ preX(start[x], a));  // @x
    }  // @x

    // Fenwick f added up over a[l..r]'s values with index < m (the O(log N) value nodes covering 0..m-1)
    template <class V>
    V below(long long l, long long r, int m, const vector<V>& f) const {
        V res = 0;
        for (int lo = size, hi = size + m; lo < hi; lo >>= 1, hi >>= 1) {
            if (lo & 1) res += in(f, lo++, l, r);
            if (hi & 1) res += in(f, --hi, l, r);
        }
        return res;
    }
  // @x
    // the xor of a[l..r]'s values with index < m  // @x
    T belowX(long long l, long long r, int m) const {  // @x
        T res = 0;  // @x
        for (int lo = size, hi = size + m; lo < hi; lo >>= 1, hi >>= 1) {  // @x
            if (lo & 1) res ^= inX(lo++, l, r);  // @x
            if (hi & 1) res ^= inX(--hi, l, r);  // @x
        }  // @x
        return res;  // @x
    }  // @x

    // the index (into vals) of the k-th smallest of a[l..r]
    int kth(long long l, long long r, long long k) const {
        int x = 1;
        while (x < size) {
            auto [a, b] = span(2 * x, l, r);
            long long c = pre(cnt, start[2 * x], b) - pre(cnt, start[2 * x], a);  // how many of a[l..r] are in the left half
            if (k <= c) x = 2 * x;
            else k -= c, x = 2 * x + 1;
        }
        return x - size;
    }
  // @s
    // the sum of the k smallest of a[l..r]  // @s
    S first(long long l, long long r, long long k) const {  // @s
        if (k == 0) return 0;  // @s
        int x = 1;  // @s
        S res = 0;  // @s
        while (x < size) {  // @s
            int y = 2 * x, s = start[y];  // @s
            auto [a, b] = span(y, l, r);  // @s
            long long c = pre(cnt, s, b) - pre(cnt, s, a);  // @s
            if (k <= c) x = y;  // @s
            else res += pre(sm, s, b) - pre(sm, s, a), k -= c, x = y + 1;  // the whole left half is among them  // @s
        }  // @s
        return res + S(vals[x - size]) * k;  // @s
    }  // @s
};
'''

MARK = re.compile(r"\s*(?:#|//) ?@(s|x|sx|NOS|NOSX|SO|XO|SX)$")


def pick(text, sums, xor):
    keep = {"s": sums, "x": xor, "sx": sums or xor, "NOS": not sums, "NOSX": not sums and not xor,
            "SO": sums and not xor, "XO": xor and not sums, "SX": sums and xor}
    out = []
    for line in text.split("\n"):
        m = MARK.search(line)
        if m is None:
            out.append(line)
        elif keep[m.group(1)]:
            out.append(line[:m.start()])
    return "\n".join(out)


def clean_docs(text, lang):
    """Leave the index rule (0 <= l <= r < n, 0 <= i < n) to note_lang.write_template, which adds it with the check
    (bounds.py); keep the other rules (k, n >= 1) in its form, "needs <rule>, else IndexError", so it joins them."""
    cm = "    # " if lang == "py" else "    // "
    err = "IndexError" if lang == "py" else "throws out_of_range"
    lines, out, k = text.split("\n"), [], 0
    while k < len(lines):
        if not lines[k].startswith(cm + "O("):
            out.append(lines[k])
            k += 1
            continue
        j = k
        while j < len(lines) and lines[j].startswith(cm):
            j += 1
        words = " ".join(ln[len(cm):].strip() for ln in lines[k:j])
        words = words.replace("needs 0 <= l <= r < n and ", "needs ")
        words = re.sub(r";? needs 0 <= (?:l <= r|i) < n, else (?:raises IndexError|throws out_of_range)", "", words)
        words = words.replace("else raises IndexError", "else " + err)
        out += textwrap.wrap(words, 120, initial_indent=cm, subsequent_indent=cm, break_long_words=False,
                             break_on_hyphens=False)
        k = j
    return "\n".join(out)


BASE = ["countGtX", "countGteX", "countInValRange", "countLtX", "countLteX", "kthSmallest", "largestLtX", "largestLteX",
        "maxAll", "minAll", "pointAssign", "rangeMax", "rangeMin", "smallestGtX", "smallestGteX"]
SUMS = ["sumAbsDiffToX", "sumGtX", "sumGteX", "sumInValRange", "sumKthLargestRange", "sumKthSmallestRange",
        "sumLargestK", "sumLtX", "sumLteX", "sumSmallestK"]
XORS = ["xorGtX", "xorGteX", "xorInValRange", "xorLtX", "xorLteX"]
TYPE = "value-seg-of-fenwicks"


def header(cm, sums, xor):
    cost = {op: "log^2(N)" for op in BASE + (SUMS if sums else []) + (XORS if xor else [])}
    cost.update(countOccurrences="log(N)", pointGet="1", getAll="N")
    if sums:
        cost.update(rangeSum="log(N)", sumAll="1")
    ops = sorted(cost)
    node = "pos[1*N*log(N)] cnt[1*N*log(N)]" + (" sm[1*N*log(N)]" if sums else "") + (" xr[1*N*log(N)]" if xor else "")
    lines = [f"{cm} @operations: {' '.join(ops)}", f"{cm} @data-structure-type: {TYPE}", f"{cm} @values: offline",
             f"{cm} @complexities:"]
    lines += [f"{cm}   {op}: {cost[op]}" for op in ops] + [f"{cm}   build: N*log(N)"]
    lines += [f"{cm} @memory:", f"{cm}   layout: pow2-iterative", f"{cm}   node: {node}", f"{cm}   tags: none",
              f"{cm}   other: vals[1*N] A[1*N] start[2*N]",
              f"{cm}   note: the constructor takes every (i, v) a pointAssign will ever use, so N is the array length "
              f"plus that list's length; a seg tree over those values, each node keeping the positions that ever hold "
              f"one of its values with Fenwick trees over them; every (position, value) pair is in log N nodes"]
    return "\n".join(lines) + "\n"


def main():
    for sums, xor in ((False, False), (True, False), (False, True), (True, True)):
        folder = f"{TYPE}-order-stats" + ("-sums" if sums else "") + ("-xor" if xor else "")
        path = os.path.join(DIR, folder)
        os.makedirs(path, exist_ok=True)
        write_template(os.path.join(path, "template.py"), "\n" + header("#", sums, xor) + clean_docs(pick(PY, sums, xor), "py"))
        write_template(os.path.join(path, "template.cpp"), PRELUDE + header("//", sums, xor) + clean_docs(pick(CPP, sums, xor), "cpp"))
        print(folder)


if __name__ == "__main__":
    main()
