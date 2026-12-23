"""Range max / min under arithmetic progression adds: rangeAddArithSeq(l, r, start, step) (a[l] += start,
a[l + 1] += start + step, ...), rangeAdd, addAll, addArithSeqAll (a progression on the whole array) and the point ops,
with rangeMax / rangeMin / maxAll / minAll. A plain lazy seg tree can't keep a node's max under a progression add (each
element gains a different amount), but the points (i, a[i]) of a node tilt together, so its upper hull stays put.

    python3 gen_arith_hulls.py

Three structures, each without and with rangeAssign, each as max only, min only, and both (18 folders):

  hull-bridge-tree   steps of any sign: a pow2 seg tree whose nodes keep only the bridge of their upper hull and a
                     progression tag (bridge_core.py; with rangeAssign, bridge_assign_core.py); O(log^2 N) updates and
                     range queries, O(log N) maxAll.
  kinetic-seg-tree   faster queries (O(log N), maxAll O(1)) while the steps keep one sign: each node keeps its winner
                     and how much more step it takes to change; a switch of the step's sign rebuilds the tree, O(N).
  sqrt               steps of any sign, the least memory: sqrt(N log N) blocks, each a hull plus a pending slope and
                     constant.

Plus one fixed hull (convex-hull-arith-seq-max / -min / -both) for only addAll / addArithSeqAll with maxAll / minAll:
O(1) adds, O(log N) queries. The point ops and addArithSeqAll ride along at no extra memory. Lines in the code below end
with a variant marker: @mx (max and both), @mn (min and both), @b (both only), @xo (max only), @no (min only); unmarked
lines go in all three; a second marker after it, @as (with rangeAssign) or @na (without), picks the assign variant. No
fast.cpp versions yet. Then run `python3 format_long_lines.py range-queries/addAll-` and
`python3 format_long_lines.py range-queries/convex-hull-arith` (from ultimate-template-tool) and
`npm run gen:range-queries` (in site/). Folders whose op list changed must be deleted by hand.
"""
import os
import re

from bridge_core import CORE_CPP, CORE_PY, MEMBERS_CPP, SIDES_CPP, SIDES_PY
from bridge_assign_core import CORE_CPP as ACORE_CPP, CORE_PY as ACORE_PY, MEMBERS_CPP as AMEMBERS_CPP
from gen_prefix_hulls import DIR, PRELUDE, pick
from note_lang import FREE_OPS, write_template

# ------------------------------------------------------------------------------------------------ 1: hull bridge tree

BRIDGE_PY = '''
# Range max / min with rangeAddArithSeq(l, r, start, step) (a[l] += start, a[l + 1] += start + step, ...), rangeAdd,
# addAll, addArithSeqAll and point updates, steps of any sign in any order.  # @na
# addAll, addArithSeqAll, rangeAssign and point updates, steps of any sign in any order.  # @as
# Why: view a[i] as the point (i, a[i]). Adding a progression to a whole node tilts all its points together, so the
# same points stay on its upper hull. Each node keeps only the bridge of its upper hull (the hull edge crossing from
# the left child to the right one, see _pull) and a tag "index i gains base + step * i", so only the O(log N) nodes an
# update cuts get a new bridge, O(log N) each. A max walks down the bridges (a rising one: the max is on the right);
# the min uses the upper hull of -a. rangeAssign marks whole nodes "every value is on the line base + step * i": their  # @as
# hull is just their two ends, so walks stop there, and the nodes below catch up only when a later update cuts them.  # @as
# Values: any numbers (Python ints never overflow). For faster queries while your steps keep one sign, see the kinetic
# template.


class ArithSeqBridgeTree:
    __slots__ = ("n", "m", "size", "log", "val", "base", "step", "sides")  # @na
    __slots__ = ("n", "m", "size", "log", "val", "base", "step", "asg", "sides")  # @as

    # O(N)
    def __init__(self, arr):
        self.n = self.m = len(arr)
        self._build(list(arr))
__SIDES__
        self._bridges()
__CORE__
    # O(log^2 N) -- a[l] += start, a[l + 1] += start + step, ..., a[r] += start + step * (r - l) (any signs)
    def rangeAddArithSeq(self, l, r, start, step):
        self._update(1, self.log, l, r, start - step * l, step)

    # O(log^2 N) -- a[i] += v for l <= i <= r
    def rangeAdd(self, l, r, v):
        self._update(1, self.log, l, r, v, 0)

    # O(1) -- a[i] += v for every i
    def addAll(self, v):
        self._apply(1, v, 0)

    # O(1) -- a[i] += start + step * i for every i
    def addArithSeqAll(self, start, step):
        self._apply(1, start, step)

    # O(log^2 N) -- a[i] = v for l <= i <= r  # @as
    def rangeAssign(self, l, r, v):  # @as
        self._assign(1, self.log, l, r, v, 0, 0)  # @as

    # O(log^2 N) -- a[i] += v
    def pointAdd(self, i, v):
        self._update(1, self.log, i, i, v, 0)

    # O(log^2 N) -- a[i] = v
    def pointAssign(self, i, v):
        self._update(1, self.log, i, i, v - self._get(i), 0)

    # O(log^2 N) -- a[i] = max(a[i], v)
    def pointChmax(self, i, v):
        cur = self._get(i)
        if v > cur:
            self._update(1, self.log, i, i, v - cur, 0)

    # O(log^2 N) -- a[i] = min(a[i], v)
    def pointChmin(self, i, v):
        cur = self._get(i)
        if v < cur:
            self._update(1, self.log, i, i, v - cur, 0)

    # O(logN) -- a[i]
    def pointGet(self, i):
        return self._get(i)

    # O(log^2 N) -- max of a[l..r]  # @mx
    def rangeMax(self, l, r):  # @mx
        return self._query(1, self.log, l, r, 0, 0, self.sides[0])  # @mx
  # @mx
    # O(logN) -- max of the whole array  # @mx
    def maxAll(self):  # @mx
        return self._walk(1, self.log, 0, 0, self.sides[0])  # @mx
  # @b
    # O(log^2 N) -- min of a[l..r]  # @mn
    def rangeMin(self, l, r):  # @mn
        return self._query(1, self.log, l, r, 0, 0, self.sides[-1])  # @mn
  # @mn
    # O(logN) -- min of the whole array  # @mn
    def minAll(self):  # @mn
        return self._walk(1, self.log, 0, 0, self.sides[-1])  # @mn

    # O(N) -- the whole array as it is now
    def getAll(self):
        return self._values()
'''

BRIDGE_CPP = '''
// Range max / min with rangeAddArithSeq(l, r, start, step) (a[l] += start, a[l + 1] += start + step, ...), rangeAdd,
// addAll, addArithSeqAll and point updates, steps of any sign in any order.  // @na
// addAll, addArithSeqAll, rangeAssign and point updates, steps of any sign in any order.  // @as
// Why: view a[i] as the point (i, a[i]). Adding a progression to a whole node tilts all its points together, so the
// same points stay on its upper hull. Each node keeps only the bridge of its upper hull (the hull edge crossing from
// the left child to the right one, see pull) and a tag "index i gains base + step * i", so only the O(log N) nodes an
// update cuts get a new bridge, O(log N) each. A max walks down the bridges (a rising one: the max is on the right);
// the min uses the upper hull of -a. rangeAssign marks whole nodes "every value is on the line base + step * i": their  // @as
// hull is just their two ends, so walks stop there, and the nodes below catch up only when a later update cuts them.  // @as
// T: int, long long, ...; values are kept in S (long long for small T); hull tests use __int128 (a value times two
// index gaps must fit). For faster queries while your steps keep one sign, see the kinetic template.
template <typename T>
struct ArithSeqBridgeTree {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
__MEMBERS__
    int n;

    // O(N)
    explicit ArithSeqBridgeTree(const vector<T>& a) : n((int)a.size()) {
        build(vector<S>(a.begin(), a.end()));
__SIDES__
        bridges();
    }
__CORE__
    // O(log^2 N) -- a[l] += start, a[l + 1] += start + step, ..., a[r] += start + step * (r - l) (any signs)
    void rangeAddArithSeq(int l, int r, T start, T step) { update(1, lg, l, r, S(start) - S(step) * l, step); }

    // O(log^2 N) -- a[i] += v for l <= i <= r
    void rangeAdd(int l, int r, T v) { update(1, lg, l, r, v, 0); }

    // O(1) -- a[i] += v for every i
    void addAll(T v) { apply(1, v, 0); }

    // O(1) -- a[i] += start + step * i for every i
    void addArithSeqAll(T start, T step) { apply(1, start, step); }

    // O(log^2 N) -- a[i] = v for l <= i <= r  // @as
    void rangeAssign(int l, int r, T v) { assign(1, lg, l, r, v, 0, 0); }  // @as

    // O(log^2 N) -- a[i] += v
    void pointAdd(int i, T v) { update(1, lg, i, i, v, 0); }

    // O(log^2 N) -- a[i] = v
    void pointAssign(int i, T v) { update(1, lg, i, i, S(v) - get(i), 0); }

    // O(log^2 N) -- a[i] = max(a[i], v)
    void pointChmax(int i, T v) {
        S cur = get(i);
        if (v > cur) update(1, lg, i, i, S(v) - cur, 0);
    }

    // O(log^2 N) -- a[i] = min(a[i], v)
    void pointChmin(int i, T v) {
        S cur = get(i);
        if (v < cur) update(1, lg, i, i, S(v) - cur, 0);
    }

    // O(logN) -- a[i]
    T pointGet(int i) const { return T(get(i)); }

    // O(log^2 N) -- max of a[l..r]  // @mx
    S rangeMax(int l, int r) const { return best(sides.front(), l, r); }  // @mx
  // @mx
    // O(logN) -- max of the whole array  // @mx
    S maxAll() const { return walk(sides.front(), 1, lg, 0, 0); }  // @mx
  // @b
    // O(log^2 N) -- min of a[l..r]  // @mn
    S rangeMin(int l, int r) const { return best(sides.back(), l, r); }  // @mn
  // @mn
    // O(logN) -- min of the whole array  // @mn
    S minAll() const { return walk(sides.back(), 1, lg, 0, 0); }  // @mn

    // O(N) -- the whole array as it is now
    vector<T> getAll() const {
        vector<S> v(m);
        values(1, lg, 0, 0, v);
        return vector<T>(v.begin(), v.end());
    }
};
'''

# ------------------------------------------------------------------------------------------------ 2: kinetic seg tree

SIGN_DOC = '''Speed depends on the SIGNS of your rangeAddArithSeq steps (any sign is allowed and always correct):
  - steps that keep one sign (all >= 0, or all <= 0; a step of 0 is a plain add): O(log^2 N) amortized each
  - each switch of the step's sign: one extra O(N) rebuild
  - steps whose sign switches often (worst: alternating): O(N) per add, so use the hull bridge template instead
The tree starts set up for steps >= 0, so a first step < 0 counts as a switch.'''

KIN_PY = '''
# Range max / min with rangeAddArithSeq(l, r, start, step) (a[l] += start, a[l + 1] += start + step, ...), rangeAdd,
# addAll, addArithSeqAll and point updates, with fast queries.  # @na
# addAll, addArithSeqAll, rangeAssign and point updates, with fast queries.  # @as
# __SIGN_DOC__
# Why: treat a[i] as a line with slope i: a progression add raises the lines on l..r by step times their slope ("heat")
# plus a constant. Each node keeps its winner (the index of its max / min) and melt = how much more heat it takes
# before some winner below it changes; heat below a node's melt, and any constant, is just a lazy tag. Two lines cross
# once, so while the heat only grows (one sign) each pair swaps at most once, which bounds the work; for steps of the
# other sign the tree is rebuilt with slopes -i.
# rangeAssign makes a whole node equal: its winner is then the steepest line (max) or the flattest  # @as
# (min), which no heat ever changes.  # @as
# Values: any numbers (Python ints never overflow).


class KineticArithSeqTree:
    __slots__ = ("n", "sgn", "heat", "add", "mxI", "mxV", "mxM", "mnI", "mnV", "mnM")  # @b  # @na
    __slots__ = ("n", "sgn", "heat", "add", "mxI", "mxV", "mxM", "mnI", "mnV", "mnM", "asg", "asv")  # @b  # @as
    __slots__ = ("n", "sgn", "heat", "add", "mxI", "mxV", "mxM")  # @xo  # @na
    __slots__ = ("n", "sgn", "heat", "add", "mxI", "mxV", "mxM", "asg", "asv")  # @xo  # @as
    __slots__ = ("n", "sgn", "heat", "add", "mnI", "mnV", "mnM")  # @no  # @na
    __slots__ = ("n", "sgn", "heat", "add", "mnI", "mnV", "mnM", "asg", "asv")  # @no  # @as

    # O(N)
    def __init__(self, arr):
        self.n = len(arr)
        self._reset(list(arr), 1)

    def _reset(self, vals, sgn):  # build over vals, for steps of sign sgn (slopes sgn * i)
        n = self.n
        self.sgn = sgn
        self.heat = [0] * (4 * n)  # pending heat for the children (each line rises by heat * its slope) ...
        self.add = [0] * (4 * n)  # ... and pending constant
        self.asg = [False] * (4 * n)  # a pending rangeAssign for the children (before the heat and constant) ...  # @as
        self.asv = [0] * (4 * n)  # ... and its value  # @as
        self.mxI, self.mxV, self.mxM = [0] * (4 * n), [0] * (4 * n), [0] * (4 * n)  # winner index, its value, melt  # @mx
        self.mnI, self.mnV, self.mnM = [0] * (4 * n), [0] * (4 * n), [0] * (4 * n)  # the same for the min  # @mn
        self._build(1, 0, n - 1, vals)

    def _build(self, x, tl, tr, vals):
        if tl == tr:
            self.mxI[x], self.mxV[x], self.mxM[x] = tl, vals[tl], INF  # @mx
            self.mnI[x], self.mnV[x], self.mnM[x] = tl, vals[tl], INF  # @mn
            return
        tm = (tl + tr) // 2
        self._build(2 * x, tl, tm, vals)
        self._build(2 * x + 1, tm + 1, tr, vals)
        self._pull(x)

    def _apply(self, x, h, c):  # every line under x rises by h * slope + c
        sgn = self.sgn
        self.mxV[x] += sgn * self.mxI[x] * h + c  # @mx
        self.mxM[x] -= h  # @mx
        self.mnV[x] += sgn * self.mnI[x] * h + c  # @mn
        self.mnM[x] -= h  # @mn
        self.heat[x] += h
        self.add[x] += c

    def _setAll(self, x, tl, tr, v):  # every value under x becomes v  # @as
        self.mxI[x], self.mxV[x], self.mxM[x] = (tr if self.sgn > 0 else tl), v, INF  # (ties: the steeper line)  # @mx  # @as
        self.mnI[x], self.mnV[x], self.mnM[x] = (tl if self.sgn > 0 else tr), v, INF  # (ties: the flatter line)  # @mn  # @as
        self.heat[x] = self.add[x] = 0  # @as
        self.asg[x], self.asv[x] = True, v  # @as
  # @as
    def _push(self, x):  # @na
    def _push(self, x, tl, tr):  # @as
        if self.asg[x]:  # the assign came first, then the heat and constant  # @as
            tm = (tl + tr) // 2  # @as
            self._setAll(2 * x, tl, tm, self.asv[x])  # @as
            self._setAll(2 * x + 1, tm + 1, tr, self.asv[x])  # @as
            self.asg[x] = False  # @as
        h, c = self.heat[x], self.add[x]
        if h or c:
            self._apply(2 * x, h, c)
            self._apply(2 * x + 1, h, c)
            self.heat[x] = self.add[x] = 0

    def _pull(self, x):
        sgn, L, R = self.sgn, 2 * x, 2 * x + 1
        mxI, mxV, mxM = self.mxI, self.mxV, self.mxM  # @mx
        ki, kj = sgn * mxI[L], sgn * mxI[R]  # max: the larger value wins, on a tie the steeper line  # @mx
        w, o = (L, R) if mxV[L] > mxV[R] or mxV[L] == mxV[R] and ki >= kj else (R, L)  # @mx
        kw, ko = sgn * mxI[w], sgn * mxI[o]  # @mx
        mxI[x], mxV[x] = mxI[w], mxV[w]  # @mx
        melt = mxM[L] if mxM[L] < mxM[R] else mxM[R]  # @mx
        if ko > kw:  # the loser is steeper: it catches up after (gap / slope difference) more heat, rounded up  # @mx
            catch = (mxV[w] - mxV[o] + ko - kw - 1) // (ko - kw)  # @mx
            melt = catch if catch < melt else melt  # @mx
        mxM[x] = melt  # @mx
        mnI, mnV, mnM = self.mnI, self.mnV, self.mnM  # @mn
        ki, kj = sgn * mnI[L], sgn * mnI[R]  # min: the smaller value wins, on a tie the flatter line  # @mn
        w, o = (L, R) if mnV[L] < mnV[R] or mnV[L] == mnV[R] and ki <= kj else (R, L)  # @mn
        kw, ko = sgn * mnI[w], sgn * mnI[o]  # @mn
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
        self._push(x)  # (a leaf never gets here: its melt is infinite)  # @na
        self._push(x, tl, tr)  # (a leaf never gets here: its melt is infinite)  # @as
        tm = (tl + tr) // 2
        self._heat(2 * x, tl, tm, l, r, h, c)
        self._heat(2 * x + 1, tm + 1, tr, l, r, h, c)
        self._pull(x)

    def _assign(self, x, tl, tr, l, r, v):  # every value in l..r becomes v  # @as
        if r < tl or tr < l:  # @as
            return  # @as
        if l <= tl and tr <= r:  # @as
            self._setAll(x, tl, tr, v)  # @as
            return  # @as
        self._push(x, tl, tr)  # @as
        tm = (tl + tr) // 2  # @as
        self._assign(2 * x, tl, tm, l, r, v)  # @as
        self._assign(2 * x + 1, tm + 1, tr, l, r, v)  # @as
        self._pull(x)  # @as
  # @as
    def _query(self, x, tl, tr, l, r, V, sign):  # max (sign 1) / min (sign -1) over l..r, V = mxV / mnV
        if l <= tl and tr <= r:
            return V[x]
        self._push(x)  # @na
        self._push(x, tl, tr)  # @as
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
                out.append(self.mxV[x])  # @mx
                out.append(self.mnV[x])  # @no
                return
            self._push(x)  # @na
            self._push(x, tl, tr)  # @as
            tm = (tl + tr) // 2
            walk(2 * x, tl, tm)
            walk(2 * x + 1, tm + 1, tr)

        walk(1, 0, self.n - 1)
        return out

    # O(log^2 N) amortized -- a[l] += start, a[l + 1] += start + step, ..., a[r] += start + step * (r - l), while your
    # steps keep one sign; a switch of the step's sign rebuilds, O(N)
    def rangeAddArithSeq(self, l, r, start, step):
        if step and (step > 0) != (self.sgn > 0):  # the other sign: rebuild with flipped slopes, O(N)
            self._reset(self._values(), -self.sgn)
        self._heat(1, 0, self.n - 1, l, r, step if step > 0 else -step, start - step * l)

    # O(log^2 N) amortized -- a[i] += v for l <= i <= r (any sign)
    def rangeAdd(self, l, r, v):
        self._heat(1, 0, self.n - 1, l, r, 0, v)

    # O(1) -- a[i] += v for every i (any sign)
    def addAll(self, v):
        self._apply(1, 0, v)

    # O(log^2 N) amortized -- a[i] += start + step * i for every i (rangeAddArithSeq(0, n - 1, start, step): the same
    # sign rule for step)
    def addArithSeqAll(self, start, step):
        self.rangeAddArithSeq(0, self.n - 1, start, step)

    # O(log^2 N) amortized -- a[i] = v for l <= i <= r  # @as
    def rangeAssign(self, l, r, v):  # @as
        self._assign(1, 0, self.n - 1, l, r, v)  # @as

    # O(log^2 N) amortized -- a[i] += v
    def pointAdd(self, i, v):
        self._heat(1, 0, self.n - 1, i, i, 0, v)

    # O(log^2 N) amortized -- a[i] = v
    def pointAssign(self, i, v):
        self._heat(1, 0, self.n - 1, i, i, 0, v - self.pointGet(i))

    # O(log^2 N) amortized -- a[i] = max(a[i], v)
    def pointChmax(self, i, v):
        cur = self.pointGet(i)
        if v > cur:
            self._heat(1, 0, self.n - 1, i, i, 0, v - cur)

    # O(log^2 N) amortized -- a[i] = min(a[i], v)
    def pointChmin(self, i, v):
        cur = self.pointGet(i)
        if v < cur:
            self._heat(1, 0, self.n - 1, i, i, 0, v - cur)

    # O(logN) -- a[i]
    def pointGet(self, i):
        return self._query(1, 0, self.n - 1, i, i, self.mxV, 1)  # @mx
        return self._query(1, 0, self.n - 1, i, i, self.mnV, -1)  # @no

    # O(logN) -- max of a[l..r]  # @mx
    def rangeMax(self, l, r):  # @mx
        return self._query(1, 0, self.n - 1, l, r, self.mxV, 1)  # @mx
  # @mx
    # O(1) -- max of the whole array  # @mx
    def maxAll(self):  # @mx
        return self.mxV[1]  # @mx
  # @b
    # O(logN) -- min of a[l..r]  # @mn
    def rangeMin(self, l, r):  # @mn
        return self._query(1, 0, self.n - 1, l, r, self.mnV, -1)  # @mn
  # @mn
    # O(1) -- min of the whole array  # @mn
    def minAll(self):  # @mn
        return self.mnV[1]  # @mn

    # O(N) -- the whole array as it is now
    def getAll(self):
        return self._values()


INF = float("inf")  # a leaf's melt: no heat changes a single line's winner
'''

KIN_CPP = '''
// Range max / min with rangeAddArithSeq(l, r, start, step) (a[l] += start, a[l + 1] += start + step, ...), rangeAdd,
// addAll, addArithSeqAll and point updates, with fast queries.  // @na
// addAll, addArithSeqAll, rangeAssign and point updates, with fast queries.  // @as
// __SIGN_DOC__
// Why: treat a[i] as a line with slope i: a progression add raises the lines on l..r by step times their slope ("heat")
// plus a constant. Each node keeps its winner (the index of its max / min) and melt = how much more heat it takes
// before some winner below it changes; heat below a node's melt, and any constant, is just a lazy tag. Two lines cross
// once, so while the heat only grows (one sign) each pair swaps at most once, which bounds the work; for steps of the
// other sign the tree is rebuilt with slopes -i.
// rangeAssign makes a whole node equal: its winner is then the steepest line (max) or the flattest  // @as
// (min), which no heat ever changes.  // @as
// T: int, long long, ...; values are kept in S (long long for small T); crossing points use __int128.
template <typename T>
struct KineticArithSeqTree {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    static constexpr S INF = numeric_limits<S>::max();  // a leaf's melt: no heat changes a single line's winner
    int n, sgn;
    vector<S> heat, add;  // pending heat for the children (each line rises by heat * its slope) and pending constant
    vector<int> mxI;  // @mx
    vector<S> mxV, mxM;  // max: winner index, its value, melt  // @mx
    vector<int> mnI;  // @mn
    vector<S> mnV, mnM;  // the same for the min  // @mn
    vector<char> asg;  // a pending rangeAssign for the children (before the heat and constant) ...  // @as
    vector<S> asv;  // ... and its value  // @as

    // O(N)
    explicit KineticArithSeqTree(const vector<T>& a) : n((int)a.size()) { reset(vector<S>(a.begin(), a.end()), 1); }

    // build over vals, for steps of sign sg (slopes sg * i)
    void reset(const vector<S>& vals, int sg) {
        sgn = sg;
        heat.assign(4 * n, 0), add.assign(4 * n, 0);
        mxI.assign(4 * n, 0), mxV.assign(4 * n, 0), mxM.assign(4 * n, 0);  // @mx
        mnI.assign(4 * n, 0), mnV.assign(4 * n, 0), mnM.assign(4 * n, 0);  // @mn
        asg.assign(4 * n, 0), asv.assign(4 * n, 0);  // @as
        build(1, 0, n - 1, vals);
    }

    void build(int x, int tl, int tr, const vector<S>& vals) {
        if (tl == tr) {
            mxI[x] = tl, mxV[x] = vals[tl], mxM[x] = INF;  // @mx
            mnI[x] = tl, mnV[x] = vals[tl], mnM[x] = INF;  // @mn
            return;
        }
        int tm = (tl + tr) / 2;
        build(2 * x, tl, tm, vals);
        build(2 * x + 1, tm + 1, tr, vals);
        pull(x);
    }

    S slope(int i) const { return S(sgn) * i; }

    // every line under x rises by h * slope + c
    void apply(int x, S h, S c) {
        mxV[x] += slope(mxI[x]) * h + c;  // @mx
        if (mxM[x] != INF) mxM[x] -= h;  // @mx
        mnV[x] += slope(mnI[x]) * h + c;  // @mn
        if (mnM[x] != INF) mnM[x] -= h;  // @mn
        heat[x] += h, add[x] += c;
    }

    // every value under x becomes v  // @as
    void setAll(int x, int tl, int tr, S v) {  // @as
        mxI[x] = sgn > 0 ? tr : tl, mxV[x] = v, mxM[x] = INF;  // (ties: the steeper line)  // @mx  // @as
        mnI[x] = sgn > 0 ? tl : tr, mnV[x] = v, mnM[x] = INF;  // (ties: the flatter line)  // @mn  // @as
        heat[x] = add[x] = 0, asg[x] = 1, asv[x] = v;  // @as
    }  // @as
  // @as
    void push(int x) {  // @na
    void push(int x, int tl, int tr) {  // @as
        if (asg[x]) {  // the assign came first, then the heat and constant  // @as
            int tm = (tl + tr) / 2;  // @as
            setAll(2 * x, tl, tm, asv[x]), setAll(2 * x + 1, tm + 1, tr, asv[x]), asg[x] = 0;  // @as
        }  // @as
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
        {  // max: the larger value wins, on a tie the steeper line (it stays ahead as heat grows)  // @mx
            bool left = mxV[L] > mxV[R] || (mxV[L] == mxV[R] && slope(mxI[L]) >= slope(mxI[R]));  // @mx
            int w = left ? L : R, o = left ? R : L;  // @mx
            mxI[x] = mxI[w], mxV[x] = mxV[w];  // @mx
            mxM[x] = min(mxM[L], mxM[R]);  // @mx
            S kw = slope(mxI[w]), ko = slope(mxI[o]);  // @mx
            if (ko > kw) mxM[x] = min(mxM[x], catchUp((__int128)mxV[w] - mxV[o], ko - kw));  // @mx
        }  // @mx
        {  // min: the smaller value wins, on a tie the flatter line  // @mn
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
        push(x);  // (a leaf never gets here: its melt is infinite)  // @na
        push(x, tl, tr);  // (a leaf never gets here: its melt is infinite)  // @as
        int tm = (tl + tr) / 2;
        heatUp(2 * x, tl, tm, l, r, h, c);
        heatUp(2 * x + 1, tm + 1, tr, l, r, h, c);
        pull(x);
    }

    // every value in l..r becomes v  // @as
    void assign(int x, int tl, int tr, int l, int r, S v) {  // @as
        if (r < tl || tr < l) return;  // @as
        if (l <= tl && tr <= r) return setAll(x, tl, tr, v);  // @as
        push(x, tl, tr);  // @as
        int tm = (tl + tr) / 2;  // @as
        assign(2 * x, tl, tm, l, r, v), assign(2 * x + 1, tm + 1, tr, l, r, v);  // @as
        pull(x);  // @as
    }  // @as
  // @as
    // max (sign 1) / min (sign -1) over l..r, V = mxV / mnV
    S query(int x, int tl, int tr, int l, int r, const vector<S>& V, int sign) {
        if (l <= tl && tr <= r) return V[x];
        push(x);  // @na
        push(x, tl, tr);  // @as
        int tm = (tl + tr) / 2;
        if (r <= tm) return query(2 * x, tl, tm, l, r, V, sign);
        if (l > tm) return query(2 * x + 1, tm + 1, tr, l, r, V, sign);
        S a = query(2 * x, tl, tm, l, r, V, sign), b = query(2 * x + 1, tm + 1, tr, l, r, V, sign);
        return (sign > 0 ? a >= b : a <= b) ? a : b;
    }

    // every a[i] now (pushes every tag down)
    void values(int x, int tl, int tr, vector<S>& out) {
        if (tl == tr) {
            out.push_back(mxV[x]);  // @mx
            out.push_back(mnV[x]);  // @no
            return;
        }
        push(x);  // @na
        push(x, tl, tr);  // @as
        int tm = (tl + tr) / 2;
        values(2 * x, tl, tm, out);
        values(2 * x + 1, tm + 1, tr, out);
    }

    // O(log^2 N) amortized -- a[l] += start, a[l + 1] += start + step, ..., a[r] += start + step * (r - l), while your
    // steps keep one sign; a switch of the step's sign rebuilds, O(N)
    void rangeAddArithSeq(int l, int r, T start, T step) {
        S st = step;
        if (st && (st > 0) != (sgn > 0)) {  // the other sign: rebuild with flipped slopes, O(N)
            vector<S> vals;
            values(1, 0, n - 1, vals);
            reset(vals, -sgn);
        }
        heatUp(1, 0, n - 1, l, r, st > 0 ? st : -st, S(start) - st * l);
    }

    // O(log^2 N) amortized -- a[i] += v for l <= i <= r (any sign)
    void rangeAdd(int l, int r, T v) { heatUp(1, 0, n - 1, l, r, 0, v); }

    // O(1) -- a[i] += v for every i (any sign)
    void addAll(T v) { apply(1, 0, v); }

    // O(log^2 N) amortized -- a[i] += start + step * i for every i (rangeAddArithSeq(0, n - 1, start, step): the same
    // sign rule for step)
    void addArithSeqAll(T start, T step) { rangeAddArithSeq(0, n - 1, start, step); }

    // O(log^2 N) amortized -- a[i] = v for l <= i <= r  // @as
    void rangeAssign(int l, int r, T v) { assign(1, 0, n - 1, l, r, v); }  // @as

    // O(log^2 N) amortized -- a[i] += v
    void pointAdd(int i, T v) { heatUp(1, 0, n - 1, i, i, 0, v); }

    // O(log^2 N) amortized -- a[i] = v
    void pointAssign(int i, T v) { heatUp(1, 0, n - 1, i, i, 0, S(v) - pointGet(i)); }

    // O(log^2 N) amortized -- a[i] = max(a[i], v)
    void pointChmax(int i, T v) {
        S cur = pointGet(i);
        if (v > cur) heatUp(1, 0, n - 1, i, i, 0, S(v) - cur);
    }

    // O(log^2 N) amortized -- a[i] = min(a[i], v)
    void pointChmin(int i, T v) {
        S cur = pointGet(i);
        if (v < cur) heatUp(1, 0, n - 1, i, i, 0, S(v) - cur);
    }

    // O(logN) -- a[i]
    T pointGet(int i) {
        return T(query(1, 0, n - 1, i, i, mxV, 1));  // @mx
        return T(query(1, 0, n - 1, i, i, mnV, -1));  // @no
    }

    // O(logN) -- max of a[l..r]  // @mx
    S rangeMax(int l, int r) { return query(1, 0, n - 1, l, r, mxV, 1); }  // @mx
  // @mx
    // O(1) -- max of the whole array  // @mx
    S maxAll() const { return mxV[1]; }  // @mx
  // @b
    // O(logN) -- min of a[l..r]  // @mn
    S rangeMin(int l, int r) { return query(1, 0, n - 1, l, r, mnV, -1); }  // @mn
  // @mn
    // O(1) -- min of the whole array  // @mn
    S minAll() const { return mnV[1]; }  // @mn

    // O(N) -- the whole array as it is now
    vector<T> getAll() {
        vector<S> v;
        values(1, 0, n - 1, v);
        return vector<T>(v.begin(), v.end());
    }
};
'''

# ------------------------------------------------------------------------------------------------ 3: sqrt blocks

SQRT_PY = '''
# Range max / min with rangeAddArithSeq(l, r, start, step) (a[l] += start, a[l + 1] += start + step, ...), rangeAdd,
# addAll, addArithSeqAll and point updates, steps of any sign in any order, in the least memory.  # @na
# addAll, addArithSeqAll, rangeAssign and point updates, steps of any sign in any order, in the least memory.  # @as
# Why: view a[i] as the point (i, a[i]). Blocks of about sqrt(N log N): each keeps base values A, a pending slope bs and
# constant bc (a[i] = A[i] + (bs + gs) * i + bc + g, where gs and g are pending for every block), and the hull of its
# points (i, A[i]), which a progression on the whole block doesn't change. An update tags the blocks it covers whole
# and rebuilds the (at most two) it cuts; a query scans the cut blocks and binary searches the hulls of the whole ones.
# A block covered by rangeAssign is marked "every base value is setV" (its best is then one of its ends) until a later  # @as
# update cuts it.  # @as
# Values: any numbers (Python ints never overflow).


class SqrtArithSeqHulls:
    __slots__ = ("n", "B", "A", "bs", "bc", "g", "gs", "up", "lo")  # @b  # @na
    __slots__ = ("n", "B", "A", "bs", "bc", "g", "gs", "up")  # @xo  # @na
    __slots__ = ("n", "B", "A", "bs", "bc", "g", "gs", "lo")  # @no  # @na
    __slots__ = ("n", "B", "A", "bs", "bc", "g", "gs", "isSet", "setV", "up", "lo")  # @b  # @as
    __slots__ = ("n", "B", "A", "bs", "bc", "g", "gs", "isSet", "setV", "up")  # @xo  # @as
    __slots__ = ("n", "B", "A", "bs", "bc", "g", "gs", "isSet", "setV", "lo")  # @no  # @as

    # O(N)
    def __init__(self, arr):
        n = self.n = len(arr)
        self.B = B = max(1, isqrt(n * n.bit_length()))  # block length
        self.A = list(arr)
        nb = (n + B - 1) // B
        self.bs = [0] * nb  # pending slope and constant of each block
        self.bc = [0] * nb
        self.g = self.gs = 0  # pending constant and slope of every block (addAll, addArithSeqAll)
        self.isSet = [False] * nb  # a block whose base values are all setV (rangeAssign)  # @as
        self.setV = [0] * nb  # @as
        self.up = [None] * nb  # indices on each block's upper hull, left to right  # @mx
        self.lo = [None] * nb  # the same for the lower hull  # @mn
        for b in range(nb):
            self._hulls(b)

    def _hulls(self, b):  # rebuild block b's hulls from A
        A, B = self.A, self.B
        rng = range(b * B, min(self.n, (b + 1) * B))
        for sign in (1, -1):  # @b
        for sign in (1,):  # @xo
        for sign in (-1,):  # @no
            h = []
            for i in rng:
                # drop the last point unless it's strictly above (upper) / below (lower) the line from the one before to i
                while len(h) >= 2 and sign * ((h[-1] - h[-2]) * (A[i] - A[h[-2]]) - (A[h[-1]] - A[h[-2]]) * (i - h[-2])) >= 0:
                    h.pop()
                h.append(i)
            if sign > 0:  # @b
                self.up[b] = h  # @b
            else:  # @b
                self.lo[b] = h  # @b
            self.up[b] = h  # @xo
            self.lo[b] = h  # @no

    def _flush(self, b):  # fold block b's pending assign, slope and constant into A
        A, s, c = self.A, self.bs[b], self.bc[b]
        rng = range(b * self.B, min(self.n, (b + 1) * self.B))
        if self.isSet[b]:  # @as
            for i in rng:  # @as
                A[i] = self.setV[b]  # @as
            self.isSet[b] = False  # @as
        if s or c:
            for i in rng:
                A[i] += s * i + c
            self.bs[b] = self.bc[b] = 0

    def _at(self, i):  # a[i] now
        b = i // self.B
        return self.A[i] + (self.bs[b] + self.gs) * i + self.bc[b] + self.g  # @na
        return (self.setV[b] if self.isSet[b] else self.A[i]) + (self.bs[b] + self.gs) * i + self.bc[b] + self.g  # @as

    def _best(self, b, sign):  # max (sign 1) / min (sign -1) over block b
        if self.isSet[b]:  # a line: one of its ends  # @as
            u, v = self._at(b * self.B), self._at(min(self.n, (b + 1) * self.B) - 1)  # @as
            return (u if u > v else v) if sign > 0 else (u if u < v else v)  # @as
        A, d = self.A, self.bs[b] + self.gs
        h = self.up[b] if sign > 0 else self.lo[b]  # @b
        h = self.up[b]  # @xo
        h = self.lo[b]  # @no
        lo, hi = 0, len(h) - 1
        while lo < hi:  # along the hull the value gets better, then stops: find where
            m = (lo + hi) // 2
            i, j = h[m], h[m + 1]
            if sign * (A[j] - A[i] + d * (j - i)) > 0:
                lo = m + 1
            else:
                hi = m
        return self._at(h[lo])

    def _rangeBest(self, l, r, sign):  # max / min over l..r
        B = self.B
        bl, br = l // B, r // B
        if bl == br:
            vals = [self._at(i) for i in range(l, r + 1)]
        else:
            vals = [self._at(i) for i in range(l, (bl + 1) * B)] + [self._at(i) for i in range(br * B, r + 1)]
            vals += [self._best(b, sign) for b in range(bl + 1, br)]
        return max(vals) if sign > 0 else min(vals)

    def _add(self, l, r, c, s):  # a[i] += c + s * i on l..r
        A, B, bs, bc = self.A, self.B, self.bs, self.bc
        bl, br = l // B, r // B
        for b in {bl, br}:  # the cut blocks: change A itself, then rebuild their hulls
            self._flush(b)
            for i in range(max(l, b * B), min(r + 1, (b + 1) * B)):
                A[i] += c + s * i
            self._hulls(b)
        for b in range(bl + 1, br):  # covered whole
            bs[b] += s
            bc[b] += c
  # @as
    def _assign(self, l, r, v):  # a[i] = v on l..r  # @as
        A, B, g, gs = self.A, self.B, self.g, self.gs  # @as
        bl, br = l // B, r // B  # @as
        for b in {bl, br}:  # the cut blocks: write A itself (net of the pending gs and g), rebuild their hulls  # @as
            self._flush(b)  # @as
            for i in range(max(l, b * B), min(r + 1, (b + 1) * B)):  # @as
                A[i] = v - g - gs * i  # @as
            self._hulls(b)  # @as
        for b in range(bl + 1, br):  # covered whole: base values v - g, slope -gs cancels the pending one  # @as
            self.isSet[b], self.setV[b], self.bs[b], self.bc[b] = True, v - g, -gs, 0  # @as

    # O(sqrt(NlogN)) -- a[l] += start, a[l + 1] += start + step, ..., a[r] += start + step * (r - l) (any signs)
    def rangeAddArithSeq(self, l, r, start, step):
        self._add(l, r, start - step * l, step)

    # O(sqrt(NlogN)) -- a[i] += v for l <= i <= r
    def rangeAdd(self, l, r, v):
        self._add(l, r, v, 0)

    # O(1) -- a[i] += v for every i
    def addAll(self, v):
        self.g += v

    # O(1) -- a[i] += start + step * i for every i
    def addArithSeqAll(self, start, step):
        self.g += start
        self.gs += step

    # O(sqrt(NlogN)) -- a[i] = v for l <= i <= r  # @as
    def rangeAssign(self, l, r, v):  # @as
        self._assign(l, r, v)  # @as

    # O(sqrt(NlogN)) -- a[i] += v
    def pointAdd(self, i, v):
        self._add(i, i, v, 0)

    # O(sqrt(NlogN)) -- a[i] = v
    def pointAssign(self, i, v):
        self._add(i, i, v - self._at(i), 0)

    # O(sqrt(NlogN)) -- a[i] = max(a[i], v)
    def pointChmax(self, i, v):
        cur = self._at(i)
        if v > cur:
            self._add(i, i, v - cur, 0)

    # O(sqrt(NlogN)) -- a[i] = min(a[i], v)
    def pointChmin(self, i, v):
        cur = self._at(i)
        if v < cur:
            self._add(i, i, v - cur, 0)

    # O(1) -- a[i]
    def pointGet(self, i):
        return self._at(i)

    # O(sqrt(NlogN)) -- max of a[l..r]  # @mx
    def rangeMax(self, l, r):  # @mx
        return self._rangeBest(l, r, 1)  # @mx
  # @mx
    # O(sqrt(NlogN)) -- max of the whole array  # @mx
    def maxAll(self):  # @mx
        return max(self._best(b, 1) for b in range(len(self.bs)))  # @mx
  # @b
    # O(sqrt(NlogN)) -- min of a[l..r]  # @mn
    def rangeMin(self, l, r):  # @mn
        return self._rangeBest(l, r, -1)  # @mn
  # @mn
    # O(sqrt(NlogN)) -- min of the whole array  # @mn
    def minAll(self):  # @mn
        return min(self._best(b, -1) for b in range(len(self.bs)))  # @mn

    # O(N) -- the whole array as it is now
    def getAll(self):
        return [self._at(i) for i in range(self.n)]
'''

SQRT_CPP = '''
// Range max / min with rangeAddArithSeq(l, r, start, step) (a[l] += start, a[l + 1] += start + step, ...), rangeAdd,
// addAll, addArithSeqAll and point updates, steps of any sign in any order, in the least memory.  // @na
// addAll, addArithSeqAll, rangeAssign and point updates, steps of any sign in any order, in the least memory.  // @as
// Why: view a[i] as the point (i, a[i]). Blocks of about sqrt(N log N): each keeps base values A, a pending slope bs and
// constant bc (a[i] = A[i] + (bs + gs) * i + bc + g, where gs and g are pending for every block), and the hull of its
// points (i, A[i]), which a progression on the whole block doesn't change. An update tags the blocks it covers whole
// and rebuilds the (at most two) it cuts; a query scans the cut blocks and binary searches the hulls of the whole ones.
// A block covered by rangeAssign is marked "every base value is setV" (its best is then one of its ends) until a later  // @as
// update cuts it.  // @as
// Each block's hull is stored in place: block b's upper hull is up[b * B .. b * B + upLen[b]). T: int, long long, ...;
// values are kept in S (long long for small T); hull tests use __int128.
template <typename T>
struct SqrtArithSeqHulls {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    int n, B, nb;
    vector<S> A, bs, bc;  // a[i] = A[i] + (bs[b] + gs) * i + bc[b] + g for i in block b
    S g = 0, gs = 0;  // pending constant and slope of every block (addAll, addArithSeqAll)
    vector<char> isSet;  // a block whose base values are all setV (rangeAssign)  // @as
    vector<S> setV;  // @as
    vector<int> up, upLen;  // @mx
    vector<int> lo, loLen;  // @mn

    // O(N)
    explicit SqrtArithSeqHulls(const vector<T>& a) : n((int)a.size()), A(a.begin(), a.end()) {
        int bits = 0;
        while ((1 << bits) <= n) bits++;
        B = max(1, (int)sqrt((double)n * bits));  // block length
        nb = (n + B - 1) / B;
        bs.assign(nb, 0), bc.assign(nb, 0);
        isSet.assign(nb, 0), setV.assign(nb, 0);  // @as
        up.assign(n, 0), upLen.assign(nb, 0);  // @mx
        lo.assign(n, 0), loLen.assign(nb, 0);  // @mn
        for (int b = 0; b < nb; b++) hulls(b);
    }

    // block b's upper (sign 1) or lower (sign -1) hull of the points (i, A[i]), written to h from index b * B
    void hullOf(int b, int sign, vector<int>& h, vector<int>& len) {
        int start = b * B, k = start;
        for (int i = start; i < min(n, start + B); i++) {
            // drop the last point unless it's strictly above (upper) / below (lower) the line from the one before to i
            while (k - start >= 2) {
                int p = h[k - 2], q = h[k - 1];
                __int128 cr = (__int128)(q - p) * (A[i] - A[p]) - (__int128)(A[q] - A[p]) * (i - p);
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

    // fold block b's pending assign, slope and constant into A
    void flush(int b) {
        int st = b * B, en = min(n, (b + 1) * B);
        if (isSet[b]) {  // @as
            for (int i = st; i < en; i++) A[i] = setV[b];  // @as
            isSet[b] = 0;  // @as
        }  // @as
        if (!bs[b] && !bc[b]) return;
        for (int i = st; i < en; i++) A[i] += bs[b] * i + bc[b];
        bs[b] = bc[b] = 0;
    }

    // a[i] now
    S at(int i) const {
        int b = i / B;
        return A[i] + (bs[b] + gs) * i + bc[b] + g;  // @na
        return (isSet[b] ? setV[b] : A[i]) + (bs[b] + gs) * i + bc[b] + g;  // @as
    }

    // max (sign 1) / min (sign -1) over block b
    S best(int b, int sign) const {
        if (isSet[b]) {  // a line: one of its ends  // @as
            S u = at(b * B), v = at(min(n, (b + 1) * B) - 1);  // @as
            return sign > 0 ? max(u, v) : min(u, v);  // @as
        }  // @as
        const vector<int>& h = sign > 0 ? up : lo;  // @b
        const vector<int>& len = sign > 0 ? upLen : loLen;  // @b
        const vector<int>& h = up;  // @xo
        const vector<int>& len = upLen;  // @xo
        const vector<int>& h = lo;  // @no
        const vector<int>& len = loLen;  // @no
        int lo_ = b * B, hi_ = b * B + len[b] - 1;
        S d = bs[b] + gs;
        while (lo_ < hi_) {  // along the hull the value gets better, then stops: find where
            int m = (lo_ + hi_) / 2, i = h[m], j = h[m + 1];
            S gain = A[j] - A[i] + d * (j - i);
            if (sign > 0 ? gain > 0 : gain < 0) lo_ = m + 1;
            else hi_ = m;
        }
        return at(h[lo_]);
    }

    // max / min over l..r
    S rangeBest(int l, int r, int sign) const {
        S res = at(l);
        auto take = [&](S v) {
            if (sign > 0 ? v > res : v < res) res = v;
        };
        int bl = l / B, br = r / B;
        if (bl == br) {
            for (int i = l + 1; i <= r; i++) take(at(i));
            return res;
        }
        for (int i = l + 1; i < (bl + 1) * B; i++) take(at(i));
        for (int b = bl + 1; b < br; b++) take(best(b, sign));
        for (int i = br * B; i <= r; i++) take(at(i));
        return res;
    }

    // a[i] += c + s * i on l..r
    void addSeq(int l, int r, S c, S s) {
        int bl = l / B, br = r / B;
        auto cut = [&](int b) {  // a cut block: change A itself, then rebuild its hulls
            flush(b);
            for (int i = max(l, b * B); i < min(r + 1, (b + 1) * B); i++) A[i] += c + s * i;
            hulls(b);
        };
        cut(bl);
        if (br != bl) cut(br);
        for (int b = bl + 1; b < br; b++) bs[b] += s, bc[b] += c;  // covered whole
    }
  // @as
    // a[i] = v on l..r  // @as
    void assignRange(int l, int r, S v) {  // @as
        int bl = l / B, br = r / B;  // @as
        auto cut = [&](int b) {  // a cut block: write A itself (net of the pending gs and g), rebuild its hulls  // @as
            flush(b);  // @as
            for (int i = max(l, b * B); i < min(r + 1, (b + 1) * B); i++) A[i] = v - g - gs * i;  // @as
            hulls(b);  // @as
        };  // @as
        cut(bl);  // @as
        if (br != bl) cut(br);  // @as
        for (int b = bl + 1; b < br; b++) isSet[b] = 1, setV[b] = v - g, bs[b] = -gs, bc[b] = 0;  // covered whole  // @as
    }  // @as

    // O(sqrt(NlogN)) -- a[l] += start, a[l + 1] += start + step, ..., a[r] += start + step * (r - l) (any signs)
    void rangeAddArithSeq(int l, int r, T start, T step) { addSeq(l, r, S(start) - S(step) * l, step); }

    // O(sqrt(NlogN)) -- a[i] += v for l <= i <= r
    void rangeAdd(int l, int r, T v) { addSeq(l, r, v, 0); }

    // O(1) -- a[i] += v for every i
    void addAll(T v) { g += v; }

    // O(1) -- a[i] += start + step * i for every i
    void addArithSeqAll(T start, T step) { g += start, gs += step; }

    // O(sqrt(NlogN)) -- a[i] = v for l <= i <= r  // @as
    void rangeAssign(int l, int r, T v) { assignRange(l, r, v); }  // @as

    // O(sqrt(NlogN)) -- a[i] += v
    void pointAdd(int i, T v) { addSeq(i, i, v, 0); }

    // O(sqrt(NlogN)) -- a[i] = v
    void pointAssign(int i, T v) { addSeq(i, i, S(v) - at(i), 0); }

    // O(sqrt(NlogN)) -- a[i] = max(a[i], v)
    void pointChmax(int i, T v) {
        S cur = at(i);
        if (v > cur) addSeq(i, i, S(v) - cur, 0);
    }

    // O(sqrt(NlogN)) -- a[i] = min(a[i], v)
    void pointChmin(int i, T v) {
        S cur = at(i);
        if (v < cur) addSeq(i, i, S(v) - cur, 0);
    }

    // O(1) -- a[i]
    T pointGet(int i) const { return T(at(i)); }

    // O(sqrt(NlogN)) -- max of a[l..r]  // @mx
    S rangeMax(int l, int r) const { return rangeBest(l, r, 1); }  // @mx
  // @mx
    // O(sqrt(NlogN)) -- max of the whole array  // @mx
    S maxAll() const {  // @mx
        S res = best(0, 1);  // @mx
        for (int b = 1; b < nb; b++) res = max(res, best(b, 1));  // @mx
        return res;  // @mx
    }  // @mx
  // @b
    // O(sqrt(NlogN)) -- min of a[l..r]  // @mn
    S rangeMin(int l, int r) const { return rangeBest(l, r, -1); }  // @mn
  // @mn
    // O(sqrt(NlogN)) -- min of the whole array  // @mn
    S minAll() const {  // @mn
        S res = best(0, -1);  // @mn
        for (int b = 1; b < nb; b++) res = min(res, best(b, -1));  // @mn
        return res;  // @mn
    }  // @mn

    // O(N) -- the whole array as it is now
    vector<T> getAll() const {
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = T(at(i));
        return out;
    }
};
'''

# ------------------------------------------------------------------------------------------------ 4: one fixed hull

HULL_PY = '''
# Max / min of the whole array with addAll(v) and addArithSeqAll(start, step) (a[i] += start + step * i for every i).
# Why: with every add so far totalling g + gs * i at index i, a[i] = A[i] + g + gs * i, where A is the array you built
# with. The points (i, A[i]) never move, so the max is the upper hull point furthest in the direction (gs, 1) and the
# min is on the lower hull: a binary search on a hull kept once at build. Adds may have any sign, in any order. Values:
# any numbers (Python ints never overflow). For range max / min or point updates, see the hull bridge template.


class ArithSeqHull:
    __slots__ = ("n", "A", "g", "gs", "up", "lo")  # @b
    __slots__ = ("n", "A", "g", "gs", "up")  # @xo
    __slots__ = ("n", "A", "g", "gs", "lo")  # @no

    # O(N)
    def __init__(self, arr):
        self.n = len(arr)
        self.A = list(arr)
        self.g = self.gs = 0  # every add so far: index i gained g + gs * i
        self.up = self._hull(1)  # indices on the upper hull of the points (i, A[i]), left to right  # @mx
        self.lo = self._hull(-1)  # the same for the lower hull  # @mn

    def _hull(self, sign):  # the upper (sign 1) or lower (sign -1) hull's indices
        A, h = self.A, []
        for i in range(self.n):
            # drop the last point unless it's strictly above (upper) / below (lower) the line from the one before to i
            while len(h) >= 2 and sign * ((h[-1] - h[-2]) * (A[i] - A[h[-2]]) - (A[h[-1]] - A[h[-2]]) * (i - h[-2])) >= 0:
                h.pop()
            h.append(i)
        return h

    def _best(self, h, sign):  # max (sign 1, upper hull) / min (sign -1, lower hull) of a[i] now
        A, d = self.A, self.gs
        lo, hi = 0, len(h) - 1
        while lo < hi:  # along the hull the value gets better, then stops: find where
            m = (lo + hi) // 2
            i, j = h[m], h[m + 1]
            if sign * (A[j] - A[i] + d * (j - i)) > 0:
                lo = m + 1
            else:
                hi = m
        i = h[lo]
        return A[i] + self.g + d * i

    # O(1) -- a[i] += v for every i
    def addAll(self, v):
        self.g += v

    # O(1) -- a[i] += start + step * i for every i
    def addArithSeqAll(self, start, step):
        self.g += start
        self.gs += step

    # O(1) -- a[i]
    def pointGet(self, i):
        return self.A[i] + self.g + self.gs * i

    # O(logN) -- max of the whole array  # @mx
    def maxAll(self):  # @mx
        return self._best(self.up, 1)  # @mx
  # @b
    # O(logN) -- min of the whole array  # @mn
    def minAll(self):  # @mn
        return self._best(self.lo, -1)  # @mn

    # O(N) -- the whole array as it is now
    def getAll(self):
        return [self.A[i] + self.g + self.gs * i for i in range(self.n)]
'''

HULL_CPP = '''
// Max / min of the whole array with addAll(v) and addArithSeqAll(start, step) (a[i] += start + step * i for every i).
// Why: with every add so far totalling g + gs * i at index i, a[i] = A[i] + g + gs * i, where A is the array you built
// with. The points (i, A[i]) never move, so the max is the upper hull point furthest in the direction (gs, 1) and the
// min is on the lower hull: a binary search on a hull kept once at build. Adds may have any sign, in any order. T: int,
// long long, ...; values are kept in S (long long for small T); hull tests use __int128. For range max / min or point
// updates, see the hull bridge template.
template <typename T>
struct ArithSeqHull {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    int n;
    vector<S> A;
    S g = 0, gs = 0;  // every add so far: index i gained g + gs * i
    vector<int> up;  // indices on the upper hull of the points (i, A[i]), left to right  // @mx
    vector<int> lo;  // the same for the lower hull  // @mn

    // O(N)
    explicit ArithSeqHull(const vector<T>& a) : n((int)a.size()), A(a.begin(), a.end()) {
        up = hull(1);  // @mx
        lo = hull(-1);  // @mn
    }

    // the upper (sign 1) or lower (sign -1) hull's indices
    vector<int> hull(int sign) const {
        vector<int> h;
        for (int i = 0; i < n; i++) {
            // drop the last point unless it's strictly above (upper) / below (lower) the line from the one before to i
            while (h.size() >= 2) {
                int p = h[h.size() - 2], q = h.back();
                __int128 cr = (__int128)(q - p) * (A[i] - A[p]) - (__int128)(A[q] - A[p]) * (i - p);
                if (sign > 0 ? cr >= 0 : cr <= 0) h.pop_back();
                else break;
            }
            h.push_back(i);
        }
        return h;
    }

    // max (sign 1, upper hull) / min (sign -1, lower hull) of a[i] now
    S best(const vector<int>& h, int sign) const {
        int lo_ = 0, hi_ = (int)h.size() - 1;
        while (lo_ < hi_) {  // along the hull the value gets better, then stops: find where
            int m = (lo_ + hi_) / 2, i = h[m], j = h[m + 1];
            S gain = A[j] - A[i] + gs * (j - i);
            if (sign > 0 ? gain > 0 : gain < 0) lo_ = m + 1;
            else hi_ = m;
        }
        return A[h[lo_]] + g + gs * h[lo_];
    }

    // O(1) -- a[i] += v for every i
    void addAll(T v) { g += v; }

    // O(1) -- a[i] += start + step * i for every i
    void addArithSeqAll(T start, T step) { g += start, gs += step; }

    // O(1) -- a[i]
    T pointGet(int i) const { return T(A[i] + g + gs * i); }

    // O(logN) -- max of the whole array  // @mx
    S maxAll() const { return best(up, 1); }  // @mx
  // @b
    // O(logN) -- min of the whole array  // @mn
    S minAll() const { return best(lo, -1); }  // @mn

    // O(N) -- the whole array as it is now
    vector<T> getAll() const {
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = T(A[i] + g + gs * i);
        return out;
    }
};
'''

# ------------------------------------------------------------------------------------------------ headers

KIN_NOTE = ("† only while your rangeAddArithSeq / addArithSeqAll steps keep one sign (all >= 0, or all <= 0; the tree "
            "starts set up for >= 0); each switch of the step's sign rebuilds the whole tree, O(N), so steps whose sign "
            "switches often make every add O(N) (use the hull bridge template then). The log^2(N) amortized bounds are "
            "proven: with slopes rising left to right, a node's winner only moves one way under adds that cover it, "
            "and an update on part of the array can undo that only in the O(log N) nodes it cuts. An add over the "
            "whole array costs O(1) plus those moves, O(N log N) in total over the whole run")

POINT = ("pointAdd", "pointAssign", "pointChmax", "pointChmin")
STRUCTS = {
    "bridge": dict(type="hull-bridge-tree", py=BRIDGE_PY, cpp=BRIDGE_CPP, layout="pow2-iterative", build="N",
                   cost=dict(rangeAddArithSeq="log^2(N)", rangeAdd="log^2(N)", addAll="1", addArithSeqAll="1",
                             rangeAssign="log^2(N)", point="log^2(N)", pointGet="log(N)", rng="log^2(N)", all="log(N)"),
                   node=lambda s: "val[1*N] " + " ".join(f"{h}P[2*N] {h}Q[2*N] {h}VP[2*N] {h}VQ[2*N]" for h in s),
                   tags="base[2*N] step[2*N]", tags_asg=" asg[2*N]", other="none",
                   note="per internal node and side: the bridge of its upper hull (two indices and their values); val: "
                        "the leaves; tags: a progression per internal node, shared by both sides",
                   note_asg="; asg marks a node whose values are all on its tag's line (rangeAssign)"),
    "kinetic": dict(type="kinetic-seg-tree", py=KIN_PY, cpp=KIN_CPP, layout="4n-recursive", build="N",
                    cost=dict(rangeAddArithSeq="log^2(N) amortized †", rangeAdd="log^2(N) amortized", addAll="1",
                              addArithSeqAll="log^2(N) amortized †", rangeAssign="log^2(N) amortized",
                              point="log^2(N) amortized", pointGet="log(N)", rng="log(N)", all="1"),
                    node=lambda s: " ".join(f"{h}I[4*N] {h}V[4*N] {h}M[4*N]" for h in s), tags="heat[4*N] add[4*N]",
                    tags_asg=" asg[4*N] asv[4*N]", other="none", cnote=KIN_NOTE,
                    note="per node and per side: the winner's index, its value now, and its melt (the heat left before "
                         "a winner below changes); tags: pending heat and constant",
                    note_asg=", and a pending rangeAssign before them"),
    "sqrt": dict(type="sqrt", py=SQRT_PY, cpp=SQRT_CPP, layout="none", build="N",
                 cost=dict(rangeAddArithSeq="sqrt(NlogN)", rangeAdd="sqrt(NlogN)", addAll="1", addArithSeqAll="1",
                           rangeAssign="sqrt(NlogN)", point="sqrt(NlogN)", pointGet="1", rng="sqrt(NlogN)",
                           all="sqrt(NlogN)"),
                 node=lambda s: "A[1*N] " + " ".join(f"{h}[1*N]" for h in s),
                 tags="bs[1*sqrt(N/logN)] bc[1*sqrt(N/logN)]", tags_asg=" isSet[1*sqrt(N/logN)] setV[1*sqrt(N/logN)]",
                 other="none",
                 note="blocks of about sqrt(N log N) values, each with its hull and a pending slope and constant",
                 note_asg=", and a pending rangeAssign"),
}
SIDES = {"max": ["max"], "min": ["min"], "both": ["max", "min"]}
SIDE_OPS = {"max": ("rangeMax", "maxAll"), "min": ("rangeMin", "minAll")}
HULL_NAMES = {"bridge": {"max": "max", "min": "min"}, "kinetic": {"max": "mx", "min": "mn"},
              "sqrt": {"max": "up", "min": "lo"}, "hull": {"max": "up", "min": "lo"}}
ASSIGN_MARK = re.compile(r"\s*(?:#|//) ?@(as|na)$")


def pick_assign(text, assign):  # keep the lines for this assign variant (@as: with rangeAssign, @na: without)
    out = []
    for line in text.split("\n"):
        m = ASSIGN_MARK.search(line)
        if m is None:
            out.append(line)
        elif (m.group(1) == "as") == assign:
            out.append(line[:m.start()])
    return "\n".join(out)


def lines(cm, cost, typ, build, mem, cnote=None):
    ops = sorted(cost)
    out = [f"{cm} @operations: {' '.join(ops)}", f"{cm} @data-structure-type: {typ}", f"{cm} @complexities:"]
    out += [f"{cm}   {op}: {cost[op]}" for op in ops] + [f"{cm}   build: {build}"]
    if cnote:
        out.append(f"{cm}   note: {cnote}")
    out += [f"{cm} @memory:"] + [f"{cm}   {k}: {v}" for k, v in mem]
    return "\n".join(out) + "\n", ops


def header(cm, key, variant, assign):
    s = STRUCTS[key]
    c = s["cost"]
    cost = {op: c[op] for op in ("rangeAddArithSeq", "rangeAdd", "addAll", "addArithSeqAll", "pointGet")}
    cost.update({op: c["point"] for op in POINT}, getAll="N")
    if assign:
        cost["rangeAssign"] = c["rangeAssign"]
    for side in SIDES[variant]:
        rng, whole = SIDE_OPS[side]
        cost[rng], cost[whole] = c["rng"], c["all"]
    names = [HULL_NAMES[key][side] for side in SIDES[variant]]
    mem = [("layout", s["layout"]), ("node", s["node"](names)), ("tags", s["tags"] + (s["tags_asg"] if assign else "")),
           ("other", s["other"]), ("note", s["note"] + (s["note_asg"] if assign else ""))]
    return lines(cm, cost, s["type"], s["build"], mem, s.get("cnote"))


def hull_header(cm, variant):
    cost = {"addAll": "1", "addArithSeqAll": "1", "pointGet": "1", "getAll": "N"}
    for side in SIDES[variant]:
        cost[SIDE_OPS[side][1]] = "log(N)"
    names = [HULL_NAMES["hull"][side] for side in SIDES[variant]]
    mem = [("layout", "none"), ("node", "A[1*N] " + " ".join(f"{h}[1*N]" for h in names)), ("tags", "none"),
           ("other", "none"), ("note", "the values you built with and the hull of their points (i, A[i])")]
    return lines(cm, cost, "convex-hull", "N", mem)


def write(folder, hpy, hcpp, py, cpp, imports="\n"):
    path = os.path.join(DIR, folder)
    os.makedirs(path, exist_ok=True)
    write_template(os.path.join(path, "template.py"), "\n" + hpy + imports + py.lstrip("\n"))
    write_template(os.path.join(path, "template.cpp"), PRELUDE + hcpp + cpp)


def main():
    written = []
    for key, s in STRUCTS.items():
        for assign in (False, True):
            core_py, core_cpp, members = (ACORE_PY, ACORE_CPP, AMEMBERS_CPP) if assign else (CORE_PY, CORE_CPP, MEMBERS_CPP)
            for variant in SIDES:
                hpy, ops = header("#", key, variant, assign)
                hcpp, _ = header("//", key, variant, assign)
                folder = "-".join(o for o in ops if o not in FREE_OPS)  # (maxAll / minAll are left out, like getAll)
                folder += "" if key == "bridge" else "__" + s["type"]
                py = s["py"].replace("# __SIGN_DOC__", "\n".join("# " + l for l in SIGN_DOC.split("\n")))
                py = pick(pick_assign(py.replace("__SIDES__", SIDES_PY).replace("__CORE__", core_py), assign), variant)
                cpp = s["cpp"].replace("// __SIGN_DOC__", "\n".join("// " + l for l in SIGN_DOC.split("\n")))
                cpp = cpp.replace("__MEMBERS__", members).replace("__SIDES__", SIDES_CPP).replace("__CORE__", core_cpp)
                cpp = pick(pick_assign(cpp, assign), variant)
                write(folder, hpy, hcpp, py, cpp, "from math import isqrt\n\n\n" if key == "sqrt" else "\n")
                written.append(folder)
    for variant in SIDES:  # one fixed hull: max, min and both share an op list, so the folders name the structure
        hpy, _ = hull_header("#", variant)
        hcpp, _ = hull_header("//", variant)
        folder = f"convex-hull-arith-seq-{variant}"
        write(folder, hpy, hcpp, pick(HULL_PY, variant), pick(HULL_CPP, variant))
        written.append(folder)
    print("\n".join(written))


if __name__ == "__main__":
    main()
