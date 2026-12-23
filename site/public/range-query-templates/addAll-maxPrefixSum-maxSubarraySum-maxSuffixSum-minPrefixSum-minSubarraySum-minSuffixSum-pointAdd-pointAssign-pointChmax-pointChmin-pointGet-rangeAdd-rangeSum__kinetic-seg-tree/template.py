# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSum-maxSubarraySum-maxSuffixSum-minPrefixSum-minSubarraySum-minSuffixSum-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeSum__kinetic-seg-tree/template.py

# @operations: addAll getAll maxPrefixSum maxSubarraySum maxSuffixSum minPrefixSum minSubarraySum minSuffixSum pointAdd pointAssign pointChmax pointChmin pointGet rangeAdd rangeSum sumAll
# @data-structure-type: kinetic-seg-tree
# @complexities:
#   addAll: log^3(N) amortized †
#   getAll: N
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
#   rangeAdd: log^3(N) amortized †
#   rangeSum: log(N)
#   sumAll: 1
#   build: N
#   note: † only while your adds keep one sign (all >= 0, or all <= 0; the tree starts set up for >= 0; point updates don't count); each switch of sign rebuilds the whole tree, O(N), so signs that switch often make every add O(N) (use the sqrt template then). log^3(N) amortized is the proven bound for kinetic trees of best subarray sums (a longer sum only gains on a shorter one, but the best prefix, suffix and subarray of a node can trade places in more ways than a single max can); in practice it runs near log^2(N). A point update does O(log N) work itself; its amortized cost counts the overtakes it can set up for later adds
# @memory:
#   layout: 4n-recursive
#   node: sm[4*N] melt[4*N] maxPreV[4*N] maxPreK[4*N] maxSufV[4*N] maxSufK[4*N] maxBestV[4*N] maxBestK[4*N] minPreV[4*N] minPreK[4*N] minSufV[4*N] minSufK[4*N] minBestV[4*N] minBestK[4*N]
#   tags: heat[4*N]
#   other: none
#   note: per node: its total, its melt (the heat left before some best below it is overtaken), and per side its best prefix / suffix / subarray sums with their lengths; tags: pending heat

# Best subarray / prefix / suffix sum of any range with rangeAdd, addAll and point updates, with fast queries.
# Speed depends on the SIGNS of your adds (any sign is allowed and always correct):
#   - adds that keep one sign (all >= 0, or all <= 0; 0 is free): O(log^3 N) amortized each (in practice near log^2 N)
#   - each switch of sign (an add < 0 after adds > 0, or the other way): one extra O(N) rebuild
#   - signs that switch often (worst: alternating): O(N) per add, so use the sqrt template instead
# The tree starts set up for adds >= 0, so a first add < 0 counts as a switch. Point updates don't count toward the
# sign.
# Why: each node keeps its total and its best prefix, suffix and subarray sums, each as a line: its value now and its
# length k, since adding v to every element raises a sum of length k by v * k ("heat" v times slope k). An add that
# covers a node and stays below its melt (the heat left before some best below it is overtaken by a longer one) is
# just a lazy tag; otherwise the tree goes down and re-picks. While the adds keep one sign a longer sum only gains on a
# shorter one, which bounds how often that happens; for adds of the other sign the tree is rebuilt with slopes -k. The
# min side keeps every sum negated, so it takes maxes too. Values: any numbers (Python ints never overflow).


class KineticSubarraySums:
    __slots__ = ("n", "sgn", "sm", "melt", "heat", "sides")

    # O(N)
    def __init__(self, arr):
        self.n = len(arr)
        self._reset(list(arr), 1)

    def _reset(self, vals, sgn):  # build over vals, for adds of sign sgn
        n = self.n
        self.sgn = sgn
        self.sm = [0] * (4 * n)  # a node's total
        self.melt = [INF] * (4 * n)  # the heat it can take before some best below it changes
        self.heat = [0] * (4 * n)  # pending heat for its children (each element gains sgn * heat)
        self.sides = [self._side(1), self._side(-1)]  # the max side, then the min side (kept negated)
        self._build(1, 0, n - 1, vals)

    def _side(self, sg):
        # (sg, preV, preK, sufV, sufK, bestV, bestK): per node, each best's value (times sg) and length
        n4 = 4 * self.n
        return (sg, [0] * n4, [0] * n4, [0] * n4, [0] * n4, [0] * n4, [0] * n4)

    @staticmethod
    def _win(v1, k1, v2, k2, c):
        # the larger line now (a tie: the one that grows faster), and when the other catches up
        if v1 < v2 or v1 == v2 and c * k1 < c * k2:
            v1, k1, v2, k2 = v2, k2, v1, k1
        d = c * (k2 - k1)  # how much faster the loser grows per unit of heat
        return v1, k1, ((v1 - v2 + d - 1) // d if d > 0 else INF)

    def _leaf(self, x, v):
        self.sm[x], self.melt[x] = v, INF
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
        self._pull(x, tl, tr)

    def _apply(self, x, length, h):  # every element under x (length of them) gains sgn * h
        self.sm[x] += self.sgn * h * length
        for sg, pV, pK, sV, sK, bV, bK in self.sides:
            c = sg * self.sgn * h
            pV[x] += c * pK[x]
            sV[x] += c * sK[x]
            bV[x] += c * bK[x]
        self.melt[x] -= h
        self.heat[x] += h

    def _push(self, x, tl, tr):
        h = self.heat[x]
        if h:
            tm = (tl + tr) // 2
            self._apply(2 * x, tm - tl + 1, h)
            self._apply(2 * x + 1, tr - tm, h)
            self.heat[x] = 0

    def _pull(self, x, tl, tr):
        L, R, sm, win = 2 * x, 2 * x + 1, self.sm, self._win
        tm = (tl + tr) // 2
        sm[x] = sm[L] + sm[R]
        melt = self.melt[L] if self.melt[L] < self.melt[R] else self.melt[R]
        for sg, pV, pK, sV, sK, bV, bK in self.sides:
            c = sg * self.sgn
            # best prefix: one inside L, or all of L then a prefix of R
            pV[x], pK[x], t1 = win(pV[L], pK[L], sg * sm[L] + pV[R], tm - tl + 1 + pK[R], c)
            # best suffix: one inside R, or a suffix of L then all of R
            sV[x], sK[x], t2 = win(sV[R], sK[R], sg * sm[R] + sV[L], tr - tm + sK[L], c)
            # best subarray: inside L, inside R, or a suffix of L then a prefix of R
            v, k, t3 = win(bV[L], bK[L], bV[R], bK[R], c)
            bV[x], bK[x], t4 = win(v, k, sV[L] + pV[R], sK[L] + pK[R], c)
            melt = min(melt, t1, t2, t3, t4)
        self.melt[x] = melt

    def _heat(self, x, tl, tr, l, r, h):  # every element on l..r gains sgn * h (h >= 0)
        if r < tl or tr < l:
            return
        if l <= tl and tr <= r and h < self.melt[x]:  # (no best below x changes)
            self._apply(x, tr - tl + 1, h)
            return
        self._push(x, tl, tr)  # (a leaf never gets here: its melt is infinite)
        tm = (tl + tr) // 2
        self._heat(2 * x, tl, tm, l, r, h)
        self._heat(2 * x + 1, tm + 1, tr, l, r, h)
        self._pull(x, tl, tr)

    def _set(self, x, tl, tr, i, v):  # a[i] = v
        if tl == tr:
            self._leaf(x, v)
            return
        self._push(x, tl, tr)
        tm = (tl + tr) // 2
        if i <= tm:
            self._set(2 * x, tl, tm, i, v)
        else:
            self._set(2 * x + 1, tm + 1, tr, i, v)
        self._pull(x, tl, tr)

    def _agg(self, x, tl, tr, l, r, side):  # (total, best prefix, best suffix, best subarray) of l..r on this side
        sg, pV, pK, sV, sK, bV, bK = side
        if l <= tl and tr <= r:
            return self.sm[x], pV[x], sV[x], bV[x]
        self._push(x, tl, tr)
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

    def _add(self, l, r, v):
        if v == 0:
            return
        if (v > 0) != (self.sgn > 0):  # the other sign: rebuild with flipped slopes, O(N)
            self._reset(self.getAll(), -self.sgn)
        self._heat(1, 0, self.n - 1, l, r, v if v > 0 else -v)

    # O(log^3 N) amortized -- a[i] += v for l <= i <= r, while your adds keep one sign; a switch of sign rebuilds,
    # O(N); needs 0 <= l <= r < n, else IndexError
    def rangeAdd(self, l, r, v):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAdd: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        self._add(l, r, v)

    # O(log^3 N) amortized -- a[i] += v for every i, while your adds keep one sign; a switch of sign rebuilds, O(N)
    def addAll(self, v):
        self._add(0, self.n - 1, v)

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
            self._push(x, tl, tr)
            tm = (tl + tr) // 2
            walk(2 * x, tl, tm)
            walk(2 * x + 1, tm + 1, tr)

        walk(1, 0, self.n - 1)
        return out


INF = float("inf")  # a leaf's melt: nothing in it can be overtaken
