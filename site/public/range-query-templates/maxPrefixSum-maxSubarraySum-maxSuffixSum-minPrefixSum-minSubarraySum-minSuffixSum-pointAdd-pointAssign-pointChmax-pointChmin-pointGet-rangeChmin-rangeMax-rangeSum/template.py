# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/maxPrefixSum-maxSubarraySum-maxSuffixSum-minPrefixSum-minSubarraySum-minSuffixSum-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeChmin-rangeMax-rangeSum/template.py

# @operations: getAll maxAll maxPrefixSum maxSubarraySum maxSuffixSum minPrefixSum minSubarraySum minSuffixSum pointAdd pointAssign pointChmax pointChmin pointGet rangeChmin rangeMax rangeSum sumAll
# @data-structure-type: beats
# @complexities:
#   getAll: N
#   maxAll: 1
#   maxPrefixSum: log(N)
#   maxSubarraySum: log(N)
#   maxSuffixSum: log(N)
#   minPrefixSum: log(N)
#   minSubarraySum: log(N)
#   minSuffixSum: log(N)
#   pointAdd: log^3(N) amortized
#   pointAssign: log^3(N) amortized
#   pointChmax: log^3(N) amortized
#   pointChmin: log^3(N) amortized
#   pointGet: log(N)
#   rangeChmin: log^3(N) amortized
#   rangeMax: log(N)
#   rangeSum: log(N)
#   sumAll: 1
#   build: N
#   note: log^3(N) amortized is the bound cited for this beats + kinetic tree (Luogu P6792, SNOI2020): beats pays for the nodes a chmax walks past with the drop in distinct values, and the kinetic part pays for the overtakes, which never undo since raises only grow; in practice it runs near log^2(N). A point update does O(log N) work itself; its amortized cost counts what it can set up for later chmaxes
# @memory:
#   layout: 4n-recursive
#   node: e[4*N] e2[4*N] cnt[4*N] sm[4*N] melt[4*N] maxPreV[4*N] maxPreK[4*N] maxSufV[4*N] maxSufK[4*N] maxBestV[4*N] maxBestK[4*N] minPreV[4*N] minPreK[4*N] minSufV[4*N] minSufK[4*N] minBestV[4*N] minBestK[4*N]
#   tags: none
#   other: none
#   note: per node: b's minimum, second minimum and their count (a pending raise is read off a child's minimum being below its parent's), the sum, the melt, and per side the best prefix / suffix / subarray sums with how many minimums each holds

# Best subarray / prefix / suffix sum of any range with rangeChmin(l, r, x) (a[i] = min(a[i], x)) and point updates.
# Why: segment tree beats plus kinetic timers. The tree works on b = D * a (D = -1: b = -a, so rangeChmin on a raises
# the small values of b). Each node keeps b's minimum e, second minimum e2 and how many elements equal e; a chmax
# with e < x < e2 on a whole node just raises those minimums by d = x - e (beats; otherwise it goes down). Raising them
# by d raises each sum of a by D * d times how many of them it holds, so the node keeps its total and its best prefix,
# suffix and subarray sums as lines (value, count of minimums) and its melt: the raise it can take before some best
# below it is overtaken by one holding more minimums. A raise below the melt stays at the node; otherwise the tree goes
# down and re-picks. Raises only grow, so a winner never comes back, which bounds the work. The min side keeps every
# sum negated, so it takes maxes too. Values: any numbers (Python ints never overflow).


class ChminSubarraySums:
    D = -1  # b = D * a: rangeChmin on a is a chmax on b
    __slots__ = ("n", "e", "e2", "cnt", "sm", "melt", "sides")

    # O(N)
    def __init__(self, arr):
        n = self.n = len(arr)
        n4 = 4 * n
        self.e = [0] * n4  # per node: b's minimum ...
        self.e2 = [INF] * n4  # ... its second minimum (INF if every b is e) ...
        self.cnt = [0] * n4  # ... how many b equal e ...
        self.sm = [0] * n4  # ... the sum of a ...
        self.melt = [INF] * n4  # ... and the raise it can take before some best below it changes
        self.sides = [self._side(1), self._side(-1)]  # the max side, then the min side (kept negated)
        self._build(1, 0, n - 1, list(arr))

    def _side(self, sg):  # (sg, preV, preK, sufV, sufK, bestV, bestK): each best's sum (times sg), minimums held
        n4 = 4 * self.n
        return (sg, [0] * n4, [0] * n4, [0] * n4, [0] * n4, [0] * n4, [0] * n4)

    @staticmethod
    def _win(v1, k1, v2, k2, c):
        # the larger line now (a tie: the one that grows faster), and when the other catches up
        if v1 < v2 or v1 == v2 and c * k1 < c * k2:
            v1, k1, v2, k2 = v2, k2, v1, k1
        d = c * (k2 - k1)  # how much faster the loser grows per unit of raise
        return v1, k1, ((v1 - v2 + d - 1) // d if d > 0 else INF)

    def _leaf(self, x, v):  # a[i] = v
        self.e[x], self.e2[x], self.cnt[x], self.sm[x], self.melt[x] = self.D * v, INF, 1, v, INF
        for sg, pV, pK, sV, sK, bV, bK in self.sides:
            pV[x] = sV[x] = bV[x] = sg * v
            pK[x] = sK[x] = bK[x] = 1

    def _build(self, x, tl, tr, vals):
        if tl == tr:
            self._leaf(x, vals[tl])
            return
        tm = (tl + tr) // 2
        self._build(2 * x, tl, tm, vals)
        self._build(2 * x + 1, tm + 1, tr, vals)
        self._pull(x)

    def _apply(self, x, d):  # raise node x's minimums of b by d (d < its melt, and e + d < e2)
        self.e[x] += d
        self.sm[x] += self.D * d * self.cnt[x]
        for sg, pV, pK, sV, sK, bV, bK in self.sides:
            c = sg * self.D * d
            pV[x] += c * pK[x]
            sV[x] += c * sK[x]
            bV[x] += c * bK[x]
        self.melt[x] -= d

    def _push(self, x):  # a child whose minimum is below x's was raised along with x: catch it up
        e = self.e
        for c in (2 * x, 2 * x + 1):
            if e[c] < e[x]:
                self._apply(c, e[x] - e[c])

    def _pull(self, x):
        L, R, e, sm, win = 2 * x, 2 * x + 1, self.e, self.sm, self._win
        lo = e[L] if e[L] < e[R] else e[R]
        mL, mR = int(e[L] == lo), int(e[R] == lo)  # does the child hold x's minimum? (its counts only count then)
        e[x] = lo
        e2 = [v for v in (e[L], e[R], self.e2[L], self.e2[R]) if v > lo]
        self.e2[x] = min(e2) if e2 else INF
        self.cnt[x] = self.cnt[L] * mL + self.cnt[R] * mR
        sm[x] = sm[L] + sm[R]
        melt = min(self.melt[L] if mL else INF, self.melt[R] if mR else INF)
        for sg, pV, pK, sV, sK, bV, bK in self.sides:
            c = sg * self.D
            # best prefix: one inside L, or all of L then a prefix of R
            pV[x], pK[x], t1 = win(pV[L], pK[L] * mL, sg * sm[L] + pV[R], self.cnt[L] * mL + pK[R] * mR, c)
            # best suffix: one inside R, or a suffix of L then all of R
            sV[x], sK[x], t2 = win(sV[R], sK[R] * mR, sg * sm[R] + sV[L], self.cnt[R] * mR + sK[L] * mL, c)
            # best subarray: inside L, inside R, or a suffix of L then a prefix of R
            v, k, t3 = win(bV[L], bK[L] * mL, bV[R], bK[R] * mR, c)
            bV[x], bK[x], t4 = win(v, k, sV[L] + pV[R], sK[L] * mL + pK[R] * mR, c)
            melt = min(melt, t1, t2, t3, t4)
        self.melt[x] = melt

    def _chmax(self, x, tl, tr, l, r, v):  # b[i] = max(b[i], v) on l..r
        if r < tl or tr < l or v <= self.e[x]:
            return
        # covered, only the minimums rise (beats), and no best below changes (kinetic): stop here
        if l <= tl and tr <= r and v < self.e2[x] and v - self.e[x] < self.melt[x]:
            self._apply(x, v - self.e[x])
            return
        self._push(x)  # (a leaf never gets here: its e2 and melt are infinite)
        tm = (tl + tr) // 2
        self._chmax(2 * x, tl, tm, l, r, v)
        self._chmax(2 * x + 1, tm + 1, tr, l, r, v)
        self._pull(x)

    def _set(self, x, tl, tr, i, v):  # a[i] = v
        if tl == tr:
            self._leaf(x, v)
            return
        self._push(x)
        tm = (tl + tr) // 2
        if i <= tm:
            self._set(2 * x, tl, tm, i, v)
        else:
            self._set(2 * x + 1, tm + 1, tr, i, v)
        self._pull(x)

    def _agg(self, x, tl, tr, l, r, side):  # (sum, best prefix, best suffix, best subarray on this side) of l..r
        sg, pV, pK, sV, sK, bV, bK = side
        if l <= tl and tr <= r:
            return self.sm[x], pV[x], sV[x], bV[x]
        self._push(x)
        tm = (tl + tr) // 2
        if r <= tm:
            return self._agg(2 * x, tl, tm, l, r, side)
        if l > tm:
            return self._agg(2 * x + 1, tm + 1, tr, l, r, side)
        a = self._agg(2 * x, tl, tm, l, r, side)
        b = self._agg(2 * x + 1, tm + 1, tr, l, r, side)
        return (a[0] + b[0], max(a[1], sg * a[0] + b[1]), max(b[2], sg * b[0] + a[2]), max(a[3], b[3], a[2] + b[1]))

    def _query(self, l, r, side, k):  # field k of the aggregate (1 prefix, 2 suffix, 3 subarray)
        return self._agg(1, 0, self.n - 1, l, r, side)[k]

    def _low(self, x, tl, tr, l, r):  # min of b over l..r
        if l <= tl and tr <= r:
            return self.e[x]
        self._push(x)
        tm = (tl + tr) // 2
        if r <= tm:
            return self._low(2 * x, tl, tm, l, r)
        if l > tm:
            return self._low(2 * x + 1, tm + 1, tr, l, r)
        return min(self._low(2 * x, tl, tm, l, r), self._low(2 * x + 1, tm + 1, tr, l, r))

    # O(log^3 N) amortized -- a[i] = min(a[i], x) for l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def rangeChmin(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeChmin: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        self._chmax(1, 0, self.n - 1, l, r, self.D * x)

    # O(log^3 N) amortized -- a[i] += v; needs 0 <= i < n, else IndexError
    def pointAdd(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAdd: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self._set(1, 0, self.n - 1, i, self.pointGet(i) + v)

    # O(log^3 N) amortized -- a[i] = v; needs 0 <= i < n, else IndexError
    def pointAssign(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAssign: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self._set(1, 0, self.n - 1, i, v)

    # O(log^3 N) amortized -- a[i] = max(a[i], v); needs 0 <= i < n, else IndexError
    def pointChmax(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmax: needs 0 <= i < n, got i = {i}, n = {self.n}")
        if v > self.pointGet(i):
            self._set(1, 0, self.n - 1, i, v)

    # O(log^3 N) amortized -- a[i] = min(a[i], v); needs 0 <= i < n, else IndexError
    def pointChmin(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmin: needs 0 <= i < n, got i = {i}, n = {self.n}")
        if v < self.pointGet(i):
            self._set(1, 0, self.n - 1, i, v)

    # O(logN) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self._agg(1, 0, self.n - 1, i, i, self.sides[0])[0]

    # O(logN) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else IndexError
    def rangeSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._agg(1, 0, self.n - 1, l, r, self.sides[0])[0]

    # O(1) -- a[0] + ... + a[n - 1]
    def sumAll(self):
        return self.sm[1]

    # O(logN) -- max of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMax(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMax: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self.D * self._low(1, 0, self.n - 1, l, r)

    # O(1) -- max of the whole array
    def maxAll(self):
        return self.D * self.e[1]

    # O(logN) -- max sum of a non-empty subarray of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def maxSubarraySum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxSubarraySum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._query(l, r, self.sides[0], 3)

    # O(logN) -- max of a[l] + ... + a[i] over l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def maxPrefixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxPrefixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._query(l, r, self.sides[0], 1)

    # O(logN) -- max of a[i] + ... + a[r] over l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def maxSuffixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxSuffixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._query(l, r, self.sides[0], 2)

    # O(logN) -- min sum of a non-empty subarray of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def minSubarraySum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minSubarraySum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return -self._query(l, r, self.sides[-1], 3)

    # O(logN) -- min of a[l] + ... + a[i] over l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def minPrefixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minPrefixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return -self._query(l, r, self.sides[-1], 1)

    # O(logN) -- min of a[i] + ... + a[r] over l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def minSuffixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minSuffixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return -self._query(l, r, self.sides[-1], 2)

    # O(N) -- the whole array as it is now
    def getAll(self):
        out = []

        def walk(x, tl, tr):
            if tl == tr:
                out.append(self.sm[x])
                return
            self._push(x)
            tm = (tl + tr) // 2
            walk(2 * x, tl, tm)
            walk(2 * x + 1, tm + 1, tr)

        walk(1, 0, self.n - 1)
        return out


INF = float("inf")  # a leaf's second minimum and melt
