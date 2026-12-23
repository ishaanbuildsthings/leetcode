# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/value-seg-of-fenwicks-order-stats-sums-xor/template.py

# @operations: countGtX countGteX countInValRange countLtX countLteX countOccurrences getAll kthSmallest largestLtX largestLteX maxAll minAll pointAssign pointGet rangeMax rangeMin rangeSum smallestGtX smallestGteX sumAbsDiffToX sumAll sumGtX sumGteX sumInValRange sumKthLargestRange sumKthSmallestRange sumLargestK sumLtX sumLteX sumSmallestK xorGtX xorGteX xorInValRange xorLtX xorLteX
# @data-structure-type: value-seg-of-fenwicks
# @values: offline
# @complexities:
#   countGtX: log^2(N)
#   countGteX: log^2(N)
#   countInValRange: log^2(N)
#   countLtX: log^2(N)
#   countLteX: log^2(N)
#   countOccurrences: log(N)
#   getAll: N
#   kthSmallest: log^2(N)
#   largestLtX: log^2(N)
#   largestLteX: log^2(N)
#   maxAll: log^2(N)
#   minAll: log^2(N)
#   pointAssign: log^2(N)
#   pointGet: 1
#   rangeMax: log^2(N)
#   rangeMin: log^2(N)
#   rangeSum: log(N)
#   smallestGtX: log^2(N)
#   smallestGteX: log^2(N)
#   sumAbsDiffToX: log^2(N)
#   sumAll: 1
#   sumGtX: log^2(N)
#   sumGteX: log^2(N)
#   sumInValRange: log^2(N)
#   sumKthLargestRange: log^2(N)
#   sumKthSmallestRange: log^2(N)
#   sumLargestK: log^2(N)
#   sumLtX: log^2(N)
#   sumLteX: log^2(N)
#   sumSmallestK: log^2(N)
#   xorGtX: log^2(N)
#   xorGteX: log^2(N)
#   xorInValRange: log^2(N)
#   xorLtX: log^2(N)
#   xorLteX: log^2(N)
#   build: N*log(N)
# @memory:
#   layout: pow2-iterative
#   node: pos[1*N*log(N)] cnt[1*N*log(N)] sm[1*N*log(N)] xr[1*N*log(N)]
#   tags: none
#   other: vals[1*N] A[1*N] start[2*N]
#   note: the constructor takes every (i, v) a pointAssign will ever use, so N is the array length plus that list's length; a seg tree over those values, each node keeping the positions that ever hold one of its values with Fenwick trees over them; every (position, value) pair is in log N nodes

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
    __slots__ = ("n", "vals", "size", "A", "start", "pos", "cnt", "sm", "tot", "xr")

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
        sm = self.sm = [0] * len(pos)  # ... the sum of those values
        xr = self.xr = [0] * len(pos)  # ... the xor of those values
        self.tot = sum(arr)
        for i, k in enumerate(A):
            v = arr[i]
            x = k + size
            while x:
                j = bisect_left(pos, i, start[x], start[x + 1])
                cnt[j] += 1
                sm[j] += v
                xr[j] ^= v
                x >>= 1
        for x in range(1, 2 * size):  # each node's raw entries -> a Fenwick tree, in O(its size)
            s, e = start[x], start[x + 1]
            for j in range(s, e):
                t = j - s + 1
                p = j + (t & -t)
                if p < e:
                    cnt[p] += cnt[j]
                    sm[p] += sm[j]
                    xr[p] ^= xr[j]

    # O(1) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self.vals[self.A[i]]

    # O(N) -- the whole array
    def getAll(self):
        return [self.vals[k] for k in self.A]

    # O(log^2(N)) -- a[i] = v; (i, v) must be one of the constructor's updates (or v == a[i]), else raises ValueError;
    # needs 0 <= i < n, else IndexError
    def pointAssign(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAssign: needs 0 <= i < n, got i = {i}, n = {self.n}")
        vals, old = self.vals, self.A[i]
        k = bisect_left(vals, v)
        if k == old:
            return
        if k == len(vals) or vals[k] != v or not self._holds(k + self.size, i):
            raise ValueError("pointAssign: (i, v) was not listed in the constructor's updates")
        self._move(i, old, -1)
        self._move(i, k, 1)
        self.A[i] = k
        self.tot += v - vals[old]

    # O(log^2(N)) -- # of values < x in a[l..r]; needs 0 <= l <= r < n, else IndexError
    def countLtX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"countLtX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._below(l, r, bisect_left(self.vals, x), self.cnt)

    # O(log^2(N)) -- # of values <= x in a[l..r]; needs 0 <= l <= r < n, else IndexError
    def countLteX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"countLteX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._below(l, r, bisect_right(self.vals, x), self.cnt)

    # O(log^2(N)) -- # of values > x in a[l..r]; needs 0 <= l <= r < n, else IndexError
    def countGtX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"countGtX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return r - l + 1 - self.countLteX(l, r, x)

    # O(log^2(N)) -- # of values >= x in a[l..r]; needs 0 <= l <= r < n, else IndexError
    def countGteX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"countGteX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return r - l + 1 - self.countLtX(l, r, x)

    # O(log^2(N)) -- # of i in [l, r] with lowVal <= a[i] <= highVal (0 if lowVal > highVal); needs 0 <= l <= r < n,
    # else IndexError
    def countInValRange(self, l, r, lowVal, highVal):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"countInValRange: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if lowVal > highVal:
            return 0
        vals = self.vals
        return self._below(l, r, bisect_right(vals, highVal), self.cnt) - self._below(l, r, bisect_left(vals, lowVal),
            self.cnt)

    # O(logN) -- # of i in [l, r] with a[i] == x; needs 0 <= l <= r < n, else IndexError
    def countOccurrences(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"countOccurrences: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        k = bisect_left(self.vals, x)
        if k == len(self.vals) or self.vals[k] != x:
            return 0
        return self._in(self.cnt, k + self.size, l, r)

    # O(log^2(N)) -- the k-th smallest of a[l..r] (k = 1 is the min); needs 0 <= l <= r < n and 1 <= k <= r - l + 1,
    # else IndexError
    def kthSmallest(self, l, r, k):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"kthSmallest: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if not 1 <= k <= r - l + 1:
            raise IndexError("kthSmallest: needs 1 <= k <= r - l + 1")
        return self.vals[self._kth(l, r, k)]

    # O(log^2(N)) -- min of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMin(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMin: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self.kthSmallest(l, r, 1)

    # O(log^2(N)) -- max of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMax(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMax: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self.kthSmallest(l, r, r - l + 1)

    # O(log^2(N)) -- min of the whole array; needs n >= 1, else IndexError
    def minAll(self):
        return self.kthSmallest(0, self.n - 1, 1)

    # O(log^2(N)) -- max of the whole array; needs n >= 1, else IndexError
    def maxAll(self):
        return self.kthSmallest(0, self.n - 1, self.n)

    # O(log^2(N)) -- smallest value >= x in a[l..r]; None if there is none; needs 0 <= l <= r < n, else IndexError
    def smallestGteX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"smallestGteX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        c = self.countLtX(l, r, x)
        return None if c == r - l + 1 else self.vals[self._kth(l, r, c + 1)]

    # O(log^2(N)) -- smallest value > x in a[l..r]; None if there is none; needs 0 <= l <= r < n, else IndexError
    def smallestGtX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"smallestGtX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        c = self.countLteX(l, r, x)
        return None if c == r - l + 1 else self.vals[self._kth(l, r, c + 1)]

    # O(log^2(N)) -- largest value <= x in a[l..r]; None if there is none; needs 0 <= l <= r < n, else IndexError
    def largestLteX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"largestLteX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        c = self.countLteX(l, r, x)
        return None if c == 0 else self.vals[self._kth(l, r, c)]

    # O(log^2(N)) -- largest value < x in a[l..r]; None if there is none; needs 0 <= l <= r < n, else IndexError
    def largestLtX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"largestLtX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        c = self.countLtX(l, r, x)
        return None if c == 0 else self.vals[self._kth(l, r, c)]

    # O(logN) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else IndexError
    def rangeSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._in(self.sm, 1, l, r)  # (the root holds every position)

    # O(1) -- a[0] + ... + a[n - 1]
    def sumAll(self):
        return self.tot

    # O(log^2(N)) -- sum of the values < x in a[l..r]; needs 0 <= l <= r < n, else IndexError
    def sumLtX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"sumLtX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._below(l, r, bisect_left(self.vals, x), self.sm)

    # O(log^2(N)) -- sum of the values <= x in a[l..r]; needs 0 <= l <= r < n, else IndexError
    def sumLteX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"sumLteX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._below(l, r, bisect_right(self.vals, x), self.sm)

    # O(log^2(N)) -- sum of the values > x in a[l..r]; needs 0 <= l <= r < n, else IndexError
    def sumGtX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"sumGtX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self.rangeSum(l, r) - self.sumLteX(l, r, x)

    # O(log^2(N)) -- sum of the values >= x in a[l..r]; needs 0 <= l <= r < n, else IndexError
    def sumGteX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"sumGteX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self.rangeSum(l, r) - self.sumLtX(l, r, x)

    # O(log^2(N)) -- sum of the a[i] in [l, r] with lowVal <= a[i] <= highVal (0 if lowVal > highVal); needs
    # 0 <= l <= r < n, else IndexError
    def sumInValRange(self, l, r, lowVal, highVal):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"sumInValRange: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if lowVal > highVal:
            return 0
        vals = self.vals
        return self._below(l, r, bisect_right(vals, highVal), self.sm) - self._below(l, r, bisect_left(vals, lowVal),
            self.sm)

    # O(log^2(N)) -- sum of |a[i] - x| over i in [l, r]; needs 0 <= l <= r < n, else IndexError
    def sumAbsDiffToX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"sumAbsDiffToX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        c, s = self.countLtX(l, r, x), self.sumLtX(l, r, x)
        return x * c - s + (self.rangeSum(l, r) - s) - x * (r - l + 1 - c)

    # O(log^2(N)) -- sum of the k smallest values in a[l..r]; needs 0 <= l <= r < n and 0 <= k <= r - l + 1, else
    # IndexError
    def sumSmallestK(self, l, r, k):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"sumSmallestK: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if not 0 <= k <= r - l + 1:
            raise IndexError("sumSmallestK: needs 0 <= k <= r - l + 1")
        return self._first(l, r, k)

    # O(log^2(N)) -- sum of the k largest values in a[l..r]; needs 0 <= l <= r < n and 0 <= k <= r - l + 1, else
    # IndexError
    def sumLargestK(self, l, r, k):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"sumLargestK: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if not 0 <= k <= r - l + 1:
            raise IndexError("sumLargestK: needs 0 <= k <= r - l + 1")
        return self._in(self.sm, 1, l, r) - self._first(l, r, r - l + 1 - k)

    # O(log^2(N)) -- sum of the kFrom-th..kTo-th smallest values of a[l..r] (1-indexed, inclusive); needs
    # 0 <= l <= r < n and 1 <= kFrom <= kTo <= r - l + 1, else IndexError
    def sumKthSmallestRange(self, l, r, kFrom, kTo):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"sumKthSmallestRange: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if not 1 <= kFrom <= kTo <= r - l + 1:
            raise IndexError("sumKthSmallestRange: needs 1 <= kFrom <= kTo <= r - l + 1")
        return self._first(l, r, kTo) - self._first(l, r, kFrom - 1)

    # O(log^2(N)) -- sum of the kFrom-th..kTo-th largest values of a[l..r] (1-indexed, inclusive; (1, 3) = the 3
    # largest); needs 0 <= l <= r < n and 1 <= kFrom <= kTo <= r - l + 1, else IndexError
    def sumKthLargestRange(self, l, r, kFrom, kTo):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"sumKthLargestRange: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        m = r - l + 1
        if not 1 <= kFrom <= kTo <= m:
            raise IndexError("sumKthLargestRange: needs 1 <= kFrom <= kTo <= r - l + 1")
        return self._first(l, r, m - kFrom + 1) - self._first(l, r, m - kTo)

    # O(log^2(N)) -- xor of the values < x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n, else
    # IndexError
    def xorLtX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"xorLtX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._belowX(l, r, bisect_left(self.vals, x))

    # O(log^2(N)) -- xor of the values <= x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n,
    # else IndexError
    def xorLteX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"xorLteX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._belowX(l, r, bisect_right(self.vals, x))

    # O(log^2(N)) -- xor of the values > x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n, else
    # IndexError
    def xorGtX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"xorGtX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._inX(1, l, r) ^ self.xorLteX(l, r, x)

    # O(log^2(N)) -- xor of the values >= x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n,
    # else IndexError
    def xorGteX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"xorGteX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._inX(1, l, r) ^ self.xorLtX(l, r, x)

    # O(log^2(N)) -- xor of the a[i] in [l, r] with lowVal <= a[i] <= highVal (copies count); 0 if there are none or
    # lowVal > highVal; needs 0 <= l <= r < n, else IndexError
    def xorInValRange(self, l, r, lowVal, highVal):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"xorInValRange: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if lowVal > highVal:
            return 0
        vals = self.vals
        return self._belowX(l, r, bisect_right(vals, highVal)) ^ self._belowX(l, r, bisect_left(vals, lowVal))

    def _holds(self, x, i):  # is position i one of node x's?
        j = bisect_left(self.pos, i, self.start[x], self.start[x + 1])
        return j < self.start[x + 1] and self.pos[j] == i

    def _move(self, i, k, d):  # position i stops (d = -1) or starts (d = 1) holding vals[k]
        pos, start, cnt = self.pos, self.start, self.cnt
        sm = self.sm
        xr = self.xr
        v = self.vals[k]
        x = k + self.size
        while x:
            s, e = start[x], start[x + 1]
            t = bisect_left(pos, i, s, e) - s + 1
            while s + t - 1 < e:
                cnt[s + t - 1] += d
                sm[s + t - 1] += d * v
                xr[s + t - 1] ^= v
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

    @staticmethod
    def _preX(f, s, t):  # the first t entries of the Fenwick tree at f[s..], xored
        res = 0
        while t:
            res ^= f[s + t - 1]
            t &= t - 1
        return res

    def _in(self, f, x, l, r):  # node x's Fenwick f over its positions in [l, r]
        s, a, b = self._span(x, l, r)
        return self._pre(f, s, b) - self._pre(f, s, a)

    def _inX(self, x, l, r):  # the xor of node x's values at positions in [l, r]
        s, a, b = self._span(x, l, r)
        return self._preX(self.xr, s, b) ^ self._preX(self.xr, s, a)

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

    def _belowX(self, l, r, m):  # the xor of a[l..r]'s values with index < m
        res = 0
        for x in self._nodes(m):
            res ^= self._inX(x, l, r)
        return res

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

    def _first(self, l, r, k):  # the sum of the k smallest of a[l..r]
        if k == 0:
            return 0
        x, size, cnt, sm, res = 1, self.size, self.cnt, self.sm, 0
        while x < size:
            s, a, b = self._span(2 * x, l, r)
            c = self._pre(cnt, s, b) - self._pre(cnt, s, a)
            if k <= c:
                x = 2 * x
            else:
                res += self._pre(sm, s, b) - self._pre(sm, s, a)  # the whole left half is among them
                k -= c
                x = 2 * x + 1
        return res + k * self.vals[x - size]
