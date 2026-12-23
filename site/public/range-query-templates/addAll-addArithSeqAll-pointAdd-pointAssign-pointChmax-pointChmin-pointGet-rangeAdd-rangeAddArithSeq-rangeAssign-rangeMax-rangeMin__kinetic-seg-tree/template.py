# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-addArithSeqAll-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeAddArithSeq-rangeAssign-rangeMax-rangeMin__kinetic-seg-tree/template.py

# @operations: addAll addArithSeqAll getAll maxAll minAll pointAdd pointAssign pointChmax pointChmin pointGet rangeAdd rangeAddArithSeq rangeAssign rangeMax rangeMin
# @data-structure-type: kinetic-seg-tree
# @complexities:
#   addAll: 1
#   addArithSeqAll: log^2(N) amortized †
#   getAll: N
#   maxAll: 1
#   minAll: 1
#   pointAdd: log^2(N) amortized
#   pointAssign: log^2(N) amortized
#   pointChmax: log^2(N) amortized
#   pointChmin: log^2(N) amortized
#   pointGet: log(N)
#   rangeAdd: log^2(N) amortized
#   rangeAddArithSeq: log^2(N) amortized †
#   rangeAssign: log^2(N) amortized
#   rangeMax: log(N)
#   rangeMin: log(N)
#   build: N
#   note: † only while your rangeAddArithSeq / addArithSeqAll steps keep one sign (all >= 0, or all <= 0; the tree starts set up for >= 0); each switch of the step's sign rebuilds the whole tree, O(N), so steps whose sign switches often make every add O(N) (use the hull bridge template then). The log^2(N) amortized bounds are proven: with slopes rising left to right, a node's winner only moves one way under adds that cover it, and an update on part of the array can undo that only in the O(log N) nodes it cuts. An add over the whole array costs O(1) plus those moves, O(N log N) in total over the whole run
# @memory:
#   layout: 4n-recursive
#   node: mxI[4*N] mxV[4*N] mxM[4*N] mnI[4*N] mnV[4*N] mnM[4*N]
#   tags: heat[4*N] add[4*N] asg[4*N] asv[4*N]
#   other: none
#   note: per node and per side: the winner's index, its value now, and its melt (the heat left before a winner below changes); tags: pending heat and constant, and a pending rangeAssign before them

# Range max / min with rangeAddArithSeq(l, r, start, step) (a[l] += start, a[l + 1] += start + step, ...), rangeAdd,
# addAll, addArithSeqAll, rangeAssign and point updates, with fast queries.
# Speed depends on the SIGNS of your rangeAddArithSeq steps (any sign is allowed and always correct):
#   - steps that keep one sign (all >= 0, or all <= 0; a step of 0 is a plain add): O(log^2 N) amortized each
#   - each switch of the step's sign: one extra O(N) rebuild
#   - steps whose sign switches often (worst: alternating): O(N) per add, so use the hull bridge template instead
# The tree starts set up for steps >= 0, so a first step < 0 counts as a switch.
# Why: treat a[i] as a line with slope i: a progression add raises the lines on l..r by step times their slope ("heat")
# plus a constant. Each node keeps its winner (the index of its max / min) and melt = how much more heat it takes
# before some winner below it changes; heat below a node's melt, and any constant, is just a lazy tag. Two lines cross
# once, so while the heat only grows (one sign) each pair swaps at most once, which bounds the work; for steps of the
# other sign the tree is rebuilt with slopes -i.
# rangeAssign makes a whole node equal: its winner is then the steepest line (max) or the flattest
# (min), which no heat ever changes.
# Values: any numbers (Python ints never overflow).


class KineticArithSeqTree:
    __slots__ = ("n", "sgn", "heat", "add", "mxI", "mxV", "mxM", "mnI", "mnV", "mnM", "asg", "asv")

    # O(N)
    def __init__(self, arr):
        self.n = len(arr)
        self._reset(list(arr), 1)

    def _reset(self, vals, sgn):  # build over vals, for steps of sign sgn (slopes sgn * i)
        n = self.n
        self.sgn = sgn
        self.heat = [0] * (4 * n)  # pending heat for the children (each line rises by heat * its slope) ...
        self.add = [0] * (4 * n)  # ... and pending constant
        self.asg = [False] * (4 * n)  # a pending rangeAssign for the children (before the heat and constant) ...
        self.asv = [0] * (4 * n)  # ... and its value
        self.mxI, self.mxV, self.mxM = [0] * (4 * n), [0] * (4 * n), [0] * (4 * n)  # winner index, its value, melt
        self.mnI, self.mnV, self.mnM = [0] * (4 * n), [0] * (4 * n), [0] * (4 * n)  # the same for the min
        self._build(1, 0, n - 1, vals)

    def _build(self, x, tl, tr, vals):
        if tl == tr:
            self.mxI[x], self.mxV[x], self.mxM[x] = tl, vals[tl], INF
            self.mnI[x], self.mnV[x], self.mnM[x] = tl, vals[tl], INF
            return
        tm = (tl + tr) // 2
        self._build(2 * x, tl, tm, vals)
        self._build(2 * x + 1, tm + 1, tr, vals)
        self._pull(x)

    def _apply(self, x, h, c):  # every line under x rises by h * slope + c
        sgn = self.sgn
        self.mxV[x] += sgn * self.mxI[x] * h + c
        self.mxM[x] -= h
        self.mnV[x] += sgn * self.mnI[x] * h + c
        self.mnM[x] -= h
        self.heat[x] += h
        self.add[x] += c

    def _setAll(self, x, tl, tr, v):  # every value under x becomes v
        self.mxI[x], self.mxV[x], self.mxM[x] = (tr if self.sgn > 0 else tl), v, INF  # (ties: the steeper line)
        self.mnI[x], self.mnV[x], self.mnM[x] = (tl if self.sgn > 0 else tr), v, INF  # (ties: the flatter line)
        self.heat[x] = self.add[x] = 0
        self.asg[x], self.asv[x] = True, v

    def _push(self, x, tl, tr):
        if self.asg[x]:  # the assign came first, then the heat and constant
            tm = (tl + tr) // 2
            self._setAll(2 * x, tl, tm, self.asv[x])
            self._setAll(2 * x + 1, tm + 1, tr, self.asv[x])
            self.asg[x] = False
        h, c = self.heat[x], self.add[x]
        if h or c:
            self._apply(2 * x, h, c)
            self._apply(2 * x + 1, h, c)
            self.heat[x] = self.add[x] = 0

    def _pull(self, x):
        sgn, L, R = self.sgn, 2 * x, 2 * x + 1
        mxI, mxV, mxM = self.mxI, self.mxV, self.mxM
        ki, kj = sgn * mxI[L], sgn * mxI[R]  # max: the larger value wins, on a tie the steeper line
        w, o = (L, R) if mxV[L] > mxV[R] or mxV[L] == mxV[R] and ki >= kj else (R, L)
        kw, ko = sgn * mxI[w], sgn * mxI[o]
        mxI[x], mxV[x] = mxI[w], mxV[w]
        melt = mxM[L] if mxM[L] < mxM[R] else mxM[R]
        if ko > kw:  # the loser is steeper: it catches up after (gap / slope difference) more heat, rounded up
            catch = (mxV[w] - mxV[o] + ko - kw - 1) // (ko - kw)
            melt = catch if catch < melt else melt
        mxM[x] = melt
        mnI, mnV, mnM = self.mnI, self.mnV, self.mnM
        ki, kj = sgn * mnI[L], sgn * mnI[R]  # min: the smaller value wins, on a tie the flatter line
        w, o = (L, R) if mnV[L] < mnV[R] or mnV[L] == mnV[R] and ki <= kj else (R, L)
        kw, ko = sgn * mnI[w], sgn * mnI[o]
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
        self._push(x, tl, tr)  # (a leaf never gets here: its melt is infinite)
        tm = (tl + tr) // 2
        self._heat(2 * x, tl, tm, l, r, h, c)
        self._heat(2 * x + 1, tm + 1, tr, l, r, h, c)
        self._pull(x)

    def _assign(self, x, tl, tr, l, r, v):  # every value in l..r becomes v
        if r < tl or tr < l:
            return
        if l <= tl and tr <= r:
            self._setAll(x, tl, tr, v)
            return
        self._push(x, tl, tr)
        tm = (tl + tr) // 2
        self._assign(2 * x, tl, tm, l, r, v)
        self._assign(2 * x + 1, tm + 1, tr, l, r, v)
        self._pull(x)

    def _query(self, x, tl, tr, l, r, V, sign):  # max (sign 1) / min (sign -1) over l..r, V = mxV / mnV
        if l <= tl and tr <= r:
            return V[x]
        self._push(x, tl, tr)
        tm = (tl + tr) // 2
        if r <= tm:
            return self._query(2 * x, tl, tm, l, r, V, sign)
        if l > tm:
            return self._query(2 * x + 1, tm + 1, tr, l, r, V, sign)
        a = self._query(2 * x, tl, tm, l, r, V, sign)
        b = self._query(2 * x + 1, tm + 1, tr, l, r, V, sign)
        return a if sign * (a - b) >= 0 else b

    def _values(self):  # every a[i] now (pushes every tag down)
        out = []

        def walk(x, tl, tr):
            if tl == tr:
                out.append(self.mxV[x])
                return
            self._push(x, tl, tr)
            tm = (tl + tr) // 2
            walk(2 * x, tl, tm)
            walk(2 * x + 1, tm + 1, tr)

        walk(1, 0, self.n - 1)
        return out

    # O(log^2 N) amortized -- a[l] += start, a[l + 1] += start + step, ..., a[r] += start + step * (r - l), while your
    # steps keep one sign; a switch of the step's sign rebuilds, O(N); needs 0 <= l <= r < n, else IndexError
    def rangeAddArithSeq(self, l, r, start, step):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAddArithSeq: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if step and (step > 0) != (self.sgn > 0):  # the other sign: rebuild with flipped slopes, O(N)
            self._reset(self._values(), -self.sgn)
        self._heat(1, 0, self.n - 1, l, r, step if step > 0 else -step, start - step * l)

    # O(log^2 N) amortized -- a[i] += v for l <= i <= r (any sign); needs 0 <= l <= r < n, else IndexError
    def rangeAdd(self, l, r, v):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAdd: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        self._heat(1, 0, self.n - 1, l, r, 0, v)

    # O(1) -- a[i] += v for every i (any sign)
    def addAll(self, v):
        self._apply(1, 0, v)

    # O(log^2 N) amortized -- a[i] += start + step * i for every i (rangeAddArithSeq(0, n - 1, start, step): the same
    # sign rule for step)
    def addArithSeqAll(self, start, step):
        self.rangeAddArithSeq(0, self.n - 1, start, step)

    # O(log^2 N) amortized -- a[i] = v for l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def rangeAssign(self, l, r, v):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAssign: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        self._assign(1, 0, self.n - 1, l, r, v)

    # O(log^2 N) amortized -- a[i] += v; needs 0 <= i < n, else IndexError
    def pointAdd(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAdd: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self._heat(1, 0, self.n - 1, i, i, 0, v)

    # O(log^2 N) amortized -- a[i] = v; needs 0 <= i < n, else IndexError
    def pointAssign(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAssign: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self._heat(1, 0, self.n - 1, i, i, 0, v - self.pointGet(i))

    # O(log^2 N) amortized -- a[i] = max(a[i], v); needs 0 <= i < n, else IndexError
    def pointChmax(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmax: needs 0 <= i < n, got i = {i}, n = {self.n}")
        cur = self.pointGet(i)
        if v > cur:
            self._heat(1, 0, self.n - 1, i, i, 0, v - cur)

    # O(log^2 N) amortized -- a[i] = min(a[i], v); needs 0 <= i < n, else IndexError
    def pointChmin(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmin: needs 0 <= i < n, got i = {i}, n = {self.n}")
        cur = self.pointGet(i)
        if v < cur:
            self._heat(1, 0, self.n - 1, i, i, 0, v - cur)

    # O(logN) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self._query(1, 0, self.n - 1, i, i, self.mxV, 1)

    # O(logN) -- max of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMax(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMax: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._query(1, 0, self.n - 1, l, r, self.mxV, 1)

    # O(1) -- max of the whole array
    def maxAll(self):
        return self.mxV[1]

    # O(logN) -- min of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMin(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMin: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._query(1, 0, self.n - 1, l, r, self.mnV, -1)

    # O(1) -- min of the whole array
    def minAll(self):
        return self.mnV[1]

    # O(N) -- the whole array as it is now
    def getAll(self):
        return self._values()


INF = float("inf")  # a leaf's melt: no heat changes a single line's winner
