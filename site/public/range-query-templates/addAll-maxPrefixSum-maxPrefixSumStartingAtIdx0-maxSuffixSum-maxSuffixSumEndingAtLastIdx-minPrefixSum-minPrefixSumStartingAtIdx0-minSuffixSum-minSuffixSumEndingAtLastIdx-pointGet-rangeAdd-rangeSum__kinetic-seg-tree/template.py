# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSum-maxPrefixSumStartingAtIdx0-maxSuffixSum-maxSuffixSumEndingAtLastIdx-minPrefixSum-minPrefixSumStartingAtIdx0-minSuffixSum-minSuffixSumEndingAtLastIdx-pointGet-rangeAdd-rangeSum__kinetic-seg-tree/template.py

# @operations: addAll getAll maxPrefixSum maxPrefixSumStartingAtIdx0 maxSuffixSum maxSuffixSumEndingAtLastIdx minPrefixSum minPrefixSumStartingAtIdx0 minSuffixSum minSuffixSumEndingAtLastIdx pointGet rangeAdd rangeSum sumAll
# @data-structure-type: kinetic-seg-tree
# @complexities:
#   addAll: log^2(N) amortized †
#   getAll: N
#   maxPrefixSum: log(N)
#   maxPrefixSumStartingAtIdx0: 1
#   maxSuffixSum: log(N)
#   maxSuffixSumEndingAtLastIdx: 1
#   minPrefixSum: log(N)
#   minPrefixSumStartingAtIdx0: 1
#   minSuffixSum: log(N)
#   minSuffixSumEndingAtLastIdx: 1
#   pointGet: log(N)
#   rangeAdd: log^2(N) amortized †
#   rangeSum: log(N)
#   sumAll: 1
#   build: N
#   note: † only while your adds keep one sign (all >= 0, or all <= 0; the tree starts set up for >= 0); each switch of sign rebuilds the whole tree, O(N), so signs that switch often make every add O(N) (use the hull bridge template then). The log^2(N) amortized bound is proven: a range add tilts the prefix sums with slopes rising left to right, so a node's winner only moves one way under adds that cover it, and an add on part of the array can undo that only in the O(log N) nodes it cuts. With only addAll it is O(N log N) in total over the whole run
# @memory:
#   layout: 4n-recursive
#   node: mxI[4*N] mxV[4*N] mxM[4*N] mnI[4*N] mnV[4*N] mnM[4*N]
#   tags: heat[4*N] add[4*N]
#   other: none
#   note: per node and per side: the winner's index, its prefix sum now, and its melt (the heat left before a winner below changes); tags: pending heat and constant; the whole sum is kept apart

# Best prefix / suffix sum of any range: max / min over l <= i <= r of a[l] + ... + a[i] or of a[i] + ... + a[r], with
# rangeAdd(l, r, v) and addAll(v).
# Speed depends on the SIGNS of your adds (any sign is allowed and always correct):
#   - adds that keep one sign (all >= 0, or all <= 0; 0 is free): O(log^2 N) amortized each
#   - each switch of sign (an add < 0 after adds > 0, or the other way): one extra O(N) rebuild
#   - signs that switch often (worst: alternating): O(N) per add, so use the hull bridge template instead
# The tree starts set up for adds >= 0, so a first add < 0 counts as a switch.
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
    __slots__ = ("n", "m", "sgn", "tot", "heat", "add", "mxI", "mxV", "mxM", "mnI", "mnV", "mnM")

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
        self.mxI, self.mxV, self.mxM = [0] * (4 * m), [0] * (4 * m), [0] * (4 * m)  # winner index, its P now, melt
        self.mnI, self.mnV, self.mnM = [0] * (4 * m), [0] * (4 * m), [0] * (4 * m)  # the same for the min
        if m:
            self._build(1, 0, m - 1, P)

    def _build(self, x, tl, tr, P):
        if tl == tr:
            self.mxI[x], self.mxV[x], self.mxM[x] = tl, P[tl], INF
            self.mnI[x], self.mnV[x], self.mnM[x] = tl, P[tl], INF
            return
        tm = (tl + tr) // 2
        self._build(2 * x, tl, tm, P)
        self._build(2 * x + 1, tm + 1, tr, P)
        self._pull(x)

    def _apply(self, x, h, c):  # every line under x rises by h * slope + c
        sgn = self.sgn
        self.mxV[x] += sgn * (self.mxI[x] + 1) * h + c
        self.mxM[x] -= h
        self.mnV[x] += sgn * (self.mnI[x] + 1) * h + c
        self.mnM[x] -= h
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
        mxI, mxV, mxM = self.mxI, self.mxV, self.mxM
        i, j = mxI[L], mxI[R]  # max: the larger P wins, on a tie the steeper line (it stays ahead as heat grows)
        ki, kj = sgn * (i + 1), sgn * (j + 1)
        w, o = (L, R) if mxV[L] > mxV[R] or mxV[L] == mxV[R] and ki >= kj else (R, L)
        kw, ko = sgn * (mxI[w] + 1), sgn * (mxI[o] + 1)
        mxI[x], mxV[x] = mxI[w], mxV[w]
        melt = mxM[L] if mxM[L] < mxM[R] else mxM[R]
        if ko > kw:  # the loser is steeper: it catches up after (gap / slope difference) more heat, rounded up
            catch = (mxV[w] - mxV[o] + ko - kw - 1) // (ko - kw)
            melt = catch if catch < melt else melt
        mxM[x] = melt
        mnI, mnV, mnM = self.mnI, self.mnV, self.mnM
        i, j = mnI[L], mnI[R]  # min: the smaller P wins, on a tie the flatter line
        ki, kj = sgn * (i + 1), sgn * (j + 1)
        w, o = (L, R) if mnV[L] < mnV[R] or mnV[L] == mnV[R] and ki <= kj else (R, L)
        kw, ko = sgn * (mnI[w] + 1), sgn * (mnI[o] + 1)
        mnI[x], mnV[x] = mnI[w], mnV[w]
        melt = mnM[L] if mnM[L] < mnM[R] else mnM[R]
        if ko < kw:  # the loser is flatter: it drops below after (gap / slope difference) more heat, rounded up
            catch = (mnV[o] - mnV[w] + kw - ko - 1) // (kw - ko)
            melt = catch if catch < melt else melt
        mnM[x] = melt

    def _heat(self, x, tl, tr, l, r, h, c):  # lines on l..r rise by h * slope + c (h >= 0)
        if r < tl or tr < l:
            return
        if l <= tl and tr <= r and h < self.mxM[x] and h < self.mnM[x]:  # (no winner below x changes)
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
        return self._query(1, 0, self.m - 1, i, i, self.mxV, 1)

    def _best(self, lo, hi, V, sign):
        # max (sign 1) / min (sign -1) of P[i] now over lo <= i <= hi, -1 <= lo <= hi <= n - 1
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
                out.append(self.mxV[x])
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

    # O(log^2 N) amortized -- a[i] += v for l <= i <= r, while your adds keep one sign; a switch of sign rebuilds,
    # O(N); needs 0 <= l <= r < n, else IndexError
    def rangeAdd(self, l, r, v):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAdd: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        self._add(l, r, v)

    # O(log^2 N) amortized -- a[i] += v for every i, while your adds keep one sign; a switch of sign rebuilds, O(N)
    def addAll(self, v):
        self._add(0, self.n - 1, v)

    # O(logN) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self._at(i) - self._at(i - 1)

    # O(logN) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else IndexError
    def rangeSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._at(r) - self._at(l - 1)

    # O(1) -- a[0] + ... + a[n - 1]
    def sumAll(self):
        return self.tot

    # O(logN) -- max over l <= i <= r of a[l] + ... + a[i]; needs 0 <= l <= r < n, else IndexError
    def maxPrefixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxPrefixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._best(l, r, self.mxV, 1) - self._at(l - 1)

    # O(1) -- max over i of a[0] + ... + a[i] (a non-empty prefix)
    def maxPrefixSumStartingAtIdx0(self):
        return self._best(0, self.n - 1, self.mxV, 1)

    # O(logN) -- min over l <= i <= r of a[i] + ... + a[r]; needs 0 <= l <= r < n, else IndexError
    def minSuffixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minSuffixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._at(r) - self._best(l - 1, r - 1, self.mxV, 1)

    # O(1) -- min over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    def minSuffixSumEndingAtLastIdx(self):
        return self.tot - self._best(-1, self.n - 2, self.mxV, 1)

    # O(logN) -- min over l <= i <= r of a[l] + ... + a[i]; needs 0 <= l <= r < n, else IndexError
    def minPrefixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minPrefixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._best(l, r, self.mnV, -1) - self._at(l - 1)

    # O(1) -- min over i of a[0] + ... + a[i] (a non-empty prefix)
    def minPrefixSumStartingAtIdx0(self):
        return self._best(0, self.n - 1, self.mnV, -1)

    # O(logN) -- max over l <= i <= r of a[i] + ... + a[r]; needs 0 <= l <= r < n, else IndexError
    def maxSuffixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxSuffixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._at(r) - self._best(l - 1, r - 1, self.mnV, -1)

    # O(1) -- max over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    def maxSuffixSumEndingAtLastIdx(self):
        return self.tot - self._best(-1, self.n - 2, self.mnV, -1)

    # O(N) -- the whole array as it is now
    def getAll(self):
        P = self._prefixes() + [self.tot]
        return [P[i] - (P[i - 1] if i else 0) for i in range(self.n)]


INF = float("inf")  # a leaf's melt: no heat changes a single line's winner
