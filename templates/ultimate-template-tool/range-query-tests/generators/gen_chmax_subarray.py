"""Best subarray / prefix / suffix sum of a range under rangeChmax (or rangeChmin): segment tree beats plus kinetic
timers, as in Luogu P6792 (SNOI2020). rangeChmax(l, r, x) only raises the elements equal to a node's minimum (while x
is below its second minimum), and raising them by d raises each candidate sum by d times how many minimums it holds:
heat with slope "count of minimums", which only ever moves the winners one way.

    python3 gen_chmax_subarray.py

Two updates (rangeChmax, rangeChmin), each as max only, min only, and both (6 folders). The rangeChmin tree is the
rangeChmax tree run on -a (b = D * a with D = -1). rangeMin / minAll (rangeChmax) or rangeMax / maxAll (rangeChmin),
rangeSum, sumAll, pointGet and the point updates ride along. Lines in the code below end with a side marker (@mx, @mn,
@b, @xo, @no, see gen_prefix_hulls.py); a second marker after it, @cx (rangeChmax) or @cn (rangeChmin), picks the
update. No fast.cpp versions yet. Then run `python3 format_long_lines.py range-queries/maxPrefixSum`,
`python3 format_long_lines.py range-queries/minPrefixSum` (from ultimate-template-tool) and `npm run gen:range-queries`
(in site/).
"""
import os
import re

from gen_prefix_hulls import DIR, PRELUDE, pick
from gen_subarray_adds import QUERIES_CPP, QUERIES_PY, SIDES_CPP, SIDES_PY
from note_lang import FREE_OPS, write_template

PY = '''
# Best subarray / prefix / suffix sum of any range with rangeChmax(l, r, x) (a[i] = max(a[i], x)) and point updates.  # @cx
# Best subarray / prefix / suffix sum of any range with rangeChmin(l, r, x) (a[i] = min(a[i], x)) and point updates.  # @cn
# Why: segment tree beats plus kinetic timers. The tree works on b = D * a (D = 1: b is a itself), so every update  # @cx
# raises small values of b. Each node keeps b's minimum e, second minimum e2 and how many elements equal e; a chmax  # @cx
# Why: segment tree beats plus kinetic timers. The tree works on b = D * a (D = -1: b = -a, so rangeChmin on a raises  # @cn
# the small values of b). Each node keeps b's minimum e, second minimum e2 and how many elements equal e; a chmax  # @cn
# with e < x < e2 on a whole node just raises those minimums by d = x - e (beats; otherwise it goes down). Raising them
# by d raises each sum of a by D * d times how many of them it holds, so the node keeps its total and its best prefix,
# suffix and subarray sums as lines (value, count of minimums) and its melt: the raise it can take before some best
# below it is overtaken by one holding more minimums. A raise below the melt stays at the node; otherwise the tree goes
# down and re-picks. Raises only grow, so a winner never comes back, which bounds the work. The min side keeps every
# sum negated, so it takes maxes too. Values: any numbers (Python ints never overflow).


class ChmaxSubarraySums:  # @cx
class ChminSubarraySums:  # @cn
    D = 1  # b = D * a  # @cx
    D = -1  # b = D * a: rangeChmin on a is a chmax on b  # @cn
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
__SIDES__
        self._build(1, 0, n - 1, list(arr))

    def _side(self, sg):  # (sg, preV, preK, sufV, sufK, bestV, bestK): each best's sum (times sg), minimums held
        n4 = 4 * self.n
        return (sg, [0] * n4, [0] * n4, [0] * n4, [0] * n4, [0] * n4, [0] * n4)

    @staticmethod
    def _win(v1, k1, v2, k2, c):  # the larger line now (a tie: the one that grows faster), and when the other catches up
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

    # O(log^3 N) amortized -- a[i] = max(a[i], x) for l <= i <= r  # @cx
    def rangeChmax(self, l, r, x):  # @cx
    # O(log^3 N) amortized -- a[i] = min(a[i], x) for l <= i <= r  # @cn
    def rangeChmin(self, l, r, x):  # @cn
        self._chmax(1, 0, self.n - 1, l, r, self.D * x)

    # O(log^3 N) amortized -- a[i] += v
    def pointAdd(self, i, v):
        self._set(1, 0, self.n - 1, i, self.pointGet(i) + v)

    # O(log^3 N) amortized -- a[i] = v
    def pointAssign(self, i, v):
        self._set(1, 0, self.n - 1, i, v)

    # O(log^3 N) amortized -- a[i] = max(a[i], v)
    def pointChmax(self, i, v):
        if v > self.pointGet(i):
            self._set(1, 0, self.n - 1, i, v)

    # O(log^3 N) amortized -- a[i] = min(a[i], v)
    def pointChmin(self, i, v):
        if v < self.pointGet(i):
            self._set(1, 0, self.n - 1, i, v)

    # O(logN) -- a[i]
    def pointGet(self, i):
        return self._agg(1, 0, self.n - 1, i, i, self.sides[0])[0]

    # O(logN) -- a[l] + ... + a[r]
    def rangeSum(self, l, r):
        return self._agg(1, 0, self.n - 1, l, r, self.sides[0])[0]

    # O(1) -- a[0] + ... + a[n - 1]
    def sumAll(self):
        return self.sm[1]

    # O(logN) -- min of a[l..r]  # @cx
    def rangeMin(self, l, r):  # @cx
    # O(logN) -- max of a[l..r]  # @cn
    def rangeMax(self, l, r):  # @cn
        return self.D * self._low(1, 0, self.n - 1, l, r)

    # O(1) -- min of the whole array  # @cx
    def minAll(self):  # @cx
    # O(1) -- max of the whole array  # @cn
    def maxAll(self):  # @cn
        return self.D * self.e[1]
__QUERIES__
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
'''

CPP = '''
// Best subarray / prefix / suffix sum of any range with rangeChmax(l, r, x) (a[i] = max(a[i], x)) and point updates.  // @cx
// Best subarray / prefix / suffix sum of any range with rangeChmin(l, r, x) (a[i] = min(a[i], x)) and point updates.  // @cn
// Why: segment tree beats plus kinetic timers. The tree works on b = D * a (D = 1: b is a itself), so every update  // @cx
// raises small values of b. Each node keeps b's minimum e, second minimum e2 and how many elements equal e; a chmax  // @cx
// Why: segment tree beats plus kinetic timers. The tree works on b = D * a (D = -1: b = -a, so rangeChmin on a raises  // @cn
// the small values of b). Each node keeps b's minimum e, second minimum e2 and how many elements equal e; a chmax  // @cn
// with e < x < e2 on a whole node just raises those minimums by d = x - e (beats; otherwise it goes down). Raising them
// by d raises each sum of a by D * d times how many of them it holds, so the node keeps its total and its best prefix,
// suffix and subarray sums as lines (value, count of minimums) and its melt: the raise it can take before some best
// below it is overtaken by one holding more minimums. A raise below the melt stays at the node; otherwise the tree goes
// down and re-picks. Raises only grow, so a winner never comes back, which bounds the work. The min side keeps every
// sum negated, so it takes maxes too. T: int, long long, ...; sums are kept in S (long long for small T); crossing
// points use __int128.
template <typename T>
struct ChmaxSubarraySums {  // @cx
struct ChminSubarraySums {  // @cn
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    static constexpr S INF = numeric_limits<S>::max();  // a leaf's second minimum and melt
    static constexpr int D = 1;  // b = D * a  // @cx
    static constexpr int D = -1;  // b = D * a: rangeChmin on a is a chmax on b  // @cn
    struct Side {
        int sg;  // 1: max sums; -1: min sums, kept negated
        vector<S> preV, sufV, bestV;  // per node: its best prefix / suffix / subarray sum on this side (times sg) ...
        vector<int> preK, sufK, bestK;  // ... and how many minimums it holds (how fast it grows per unit of raise)
        Side(int sg_, int sz) : sg(sg_), preV(sz), sufV(sz), bestV(sz), preK(sz), sufK(sz), bestK(sz) {}
    };
    int n;
    vector<S> e, e2, sm, melt;  // per node: b's minimum, its second minimum (INF if none), the sum of a, and the raise
                                // it can take before some best below it changes
    vector<int> cnt;  // per node: how many b equal e
    vector<Side> sides;  // max side first, min side last

    // O(N)
    explicit ChmaxSubarraySums(const vector<T>& a) : n((int)a.size()) {  // @cx
    explicit ChminSubarraySums(const vector<T>& a) : n((int)a.size()) {  // @cn
        int SZ = 4 * n;
        e.assign(SZ, 0), e2.assign(SZ, INF), sm.assign(SZ, 0), melt.assign(SZ, INF), cnt.assign(SZ, 0);
__SIDES__
        build(1, 0, n - 1, a);
    }

    // the larger of two lines (v1, k1), (v2, k2) now (a tie: the one that grows faster), into (v, k); returns the raise
    // at which the other catches up
    static S win(S v1, int k1, S v2, int k2, int c, S& v, int& k) {
        if (v1 < v2 || (v1 == v2 && c * k1 < c * k2)) swap(v1, v2), swap(k1, k2);
        v = v1, k = k1;
        int d = c * (k2 - k1);  // how much faster the loser grows per unit of raise
        if (d <= 0) return INF;
        __int128 t = ((__int128)v1 - v2 + d - 1) / d;
        return t >= (__int128)INF ? INF : S(t);
    }

    // a[i] = v
    void leaf(int x, S v) {
        e[x] = D * v, e2[x] = INF, cnt[x] = 1, sm[x] = v, melt[x] = INF;
        for (Side& sd : sides) sd.preV[x] = sd.sufV[x] = sd.bestV[x] = sd.sg * v, sd.preK[x] = sd.sufK[x] = sd.bestK[x] = 1;
    }

    void build(int x, int tl, int tr, const vector<T>& vals) {
        if (tl == tr) return leaf(x, vals[tl]);
        int tm = (tl + tr) / 2;
        build(2 * x, tl, tm, vals), build(2 * x + 1, tm + 1, tr, vals);
        pull(x);
    }

    // raise node x's minimums of b by d (d < its melt, and e + d < e2)
    void apply(int x, S d) {
        e[x] += d;
        sm[x] += D * d * cnt[x];
        for (Side& sd : sides) {
            S c = S(sd.sg * D) * d;
            sd.preV[x] += c * sd.preK[x], sd.sufV[x] += c * sd.sufK[x], sd.bestV[x] += c * sd.bestK[x];
        }
        if (melt[x] != INF) melt[x] -= d;
    }

    // a child whose minimum is below x's was raised along with x: catch it up
    void push(int x) {
        for (int c : {2 * x, 2 * x + 1})
            if (e[c] < e[x]) apply(c, e[x] - e[c]);
    }

    void pull(int x) {
        int L = 2 * x, R = 2 * x + 1;
        S lo = min(e[L], e[R]);
        int mL = e[L] == lo, mR = e[R] == lo;  // does the child hold x's minimum? (its counts only count then)
        e[x] = lo, e2[x] = INF;
        for (S v : {e[L], e[R], e2[L], e2[R]})
            if (v > lo) e2[x] = min(e2[x], v);
        cnt[x] = cnt[L] * mL + cnt[R] * mR;
        sm[x] = sm[L] + sm[R];
        S m = min(mL ? melt[L] : INF, mR ? melt[R] : INF);
        for (Side& sd : sides) {
            int c = sd.sg * D, k;
            S v;
            // best prefix: one inside L, or all of L then a prefix of R
            m = min(m, win(sd.preV[L], sd.preK[L] * mL, sd.sg * sm[L] + sd.preV[R], cnt[L] * mL + sd.preK[R] * mR, c,
                           sd.preV[x], sd.preK[x]));
            // best suffix: one inside R, or a suffix of L then all of R
            m = min(m, win(sd.sufV[R], sd.sufK[R] * mR, sd.sg * sm[R] + sd.sufV[L], cnt[R] * mR + sd.sufK[L] * mL, c,
                           sd.sufV[x], sd.sufK[x]));
            // best subarray: inside L, inside R, or a suffix of L then a prefix of R
            m = min(m, win(sd.bestV[L], sd.bestK[L] * mL, sd.bestV[R], sd.bestK[R] * mR, c, v, k));
            m = min(m, win(v, k, sd.sufV[L] + sd.preV[R], sd.sufK[L] * mL + sd.preK[R] * mR, c, sd.bestV[x], sd.bestK[x]));
        }
        melt[x] = m;
    }

    // b[i] = max(b[i], v) on l..r
    void chmax(int x, int tl, int tr, int l, int r, S v) {
        if (r < tl || tr < l || v <= e[x]) return;
        // covered, only the minimums rise (beats), and no best below changes (kinetic): stop here
        if (l <= tl && tr <= r && v < e2[x] && v - e[x] < melt[x]) return apply(x, v - e[x]);
        push(x);  // (a leaf never gets here: its e2 and melt are infinite)
        int tm = (tl + tr) / 2;
        chmax(2 * x, tl, tm, l, r, v), chmax(2 * x + 1, tm + 1, tr, l, r, v);
        pull(x);
    }

    // a[i] = v
    void set(int x, int tl, int tr, int i, S v) {
        if (tl == tr) return leaf(x, v);
        push(x);
        int tm = (tl + tr) / 2;
        if (i <= tm) set(2 * x, tl, tm, i, v);
        else set(2 * x + 1, tm + 1, tr, i, v);
        pull(x);
    }

    struct Agg {
        S sum, pre, suf, best;  // sum, best prefix, best suffix, best subarray (on one side, times sg)
    };

    // the aggregate of l..r on side sd
    Agg agg(const Side& sd, int x, int tl, int tr, int l, int r) {
        if (l <= tl && tr <= r) return {sm[x], sd.preV[x], sd.sufV[x], sd.bestV[x]};
        push(x);
        int tm = (tl + tr) / 2;
        if (r <= tm) return agg(sd, 2 * x, tl, tm, l, r);
        if (l > tm) return agg(sd, 2 * x + 1, tm + 1, tr, l, r);
        Agg a = agg(sd, 2 * x, tl, tm, l, r), b = agg(sd, 2 * x + 1, tm + 1, tr, l, r);
        return {a.sum + b.sum, max(a.pre, sd.sg * a.sum + b.pre), max(b.suf, sd.sg * b.sum + a.suf),
                max({a.best, b.best, a.suf + b.pre})};
    }

    // field k of the aggregate (1 prefix, 2 suffix, 3 subarray)
    S query(const Side& sd, int l, int r, int k) {
        Agg g = agg(sd, 1, 0, n - 1, l, r);
        return k == 1 ? g.pre : k == 2 ? g.suf : g.best;
    }

    // min of b over l..r
    S low(int x, int tl, int tr, int l, int r) {
        if (l <= tl && tr <= r) return e[x];
        push(x);
        int tm = (tl + tr) / 2;
        if (r <= tm) return low(2 * x, tl, tm, l, r);
        if (l > tm) return low(2 * x + 1, tm + 1, tr, l, r);
        return min(low(2 * x, tl, tm, l, r), low(2 * x + 1, tm + 1, tr, l, r));
    }

    // O(log^3 N) amortized -- a[i] = max(a[i], x) for l <= i <= r  // @cx
    void rangeChmax(int l, int r, T x) { chmax(1, 0, n - 1, l, r, D * S(x)); }  // @cx
    // O(log^3 N) amortized -- a[i] = min(a[i], x) for l <= i <= r  // @cn
    void rangeChmin(int l, int r, T x) { chmax(1, 0, n - 1, l, r, D * S(x)); }  // @cn

    // O(log^3 N) amortized -- a[i] += v
    void pointAdd(int i, T v) { set(1, 0, n - 1, i, S(pointGet(i)) + v); }

    // O(log^3 N) amortized -- a[i] = v
    void pointAssign(int i, T v) { set(1, 0, n - 1, i, v); }

    // O(log^3 N) amortized -- a[i] = max(a[i], v)
    void pointChmax(int i, T v) {
        if (v > pointGet(i)) set(1, 0, n - 1, i, v);
    }

    // O(log^3 N) amortized -- a[i] = min(a[i], v)
    void pointChmin(int i, T v) {
        if (v < pointGet(i)) set(1, 0, n - 1, i, v);
    }

    // O(logN) -- a[i]
    T pointGet(int i) { return T(agg(sides.front(), 1, 0, n - 1, i, i).sum); }

    // O(logN) -- a[l] + ... + a[r]
    S rangeSum(int l, int r) { return agg(sides.front(), 1, 0, n - 1, l, r).sum; }

    // O(1) -- a[0] + ... + a[n - 1]
    S sumAll() const { return sm[1]; }

    // O(logN) -- min of a[l..r]  // @cx
    S rangeMin(int l, int r) { return D * low(1, 0, n - 1, l, r); }  // @cx
    // O(logN) -- max of a[l..r]  // @cn
    S rangeMax(int l, int r) { return D * low(1, 0, n - 1, l, r); }  // @cn

    // O(1) -- min of the whole array  // @cx
    S minAll() const { return D * e[1]; }  // @cx
    // O(1) -- max of the whole array  // @cn
    S maxAll() const { return D * e[1]; }  // @cn
__QUERIES__
    void values(int x, int tl, int tr, vector<T>& out) {
        if (tl == tr) {
            out.push_back(T(sm[x]));
            return;
        }
        push(x);
        int tm = (tl + tr) / 2;
        values(2 * x, tl, tm, out), values(2 * x + 1, tm + 1, tr, out);
    }

    // O(N) -- the whole array as it is now
    vector<T> getAll() {
        vector<T> out;
        values(1, 0, n - 1, out);
        return out;
    }
};
'''

NOTE = ("log^3(N) amortized is the bound cited for this beats + kinetic tree (Luogu P6792, SNOI2020): beats pays for "
        "the nodes a chmax walks past with the drop in distinct values, and the kinetic part pays for the overtakes, "
        "which never undo since raises only grow; in practice it runs near log^2(N). A point update does O(log N) "
        "work itself; its amortized cost counts what it can set up for later chmaxes")

UPDATE_MARK = re.compile(r"\s*(?:#|//) ?@(cx|cn)$")
UPDATES = {"cx": ("rangeChmax", "rangeMin", "minAll"), "cn": ("rangeChmin", "rangeMax", "maxAll")}
SIDE_OPS = {"max": ("maxSubarraySum", "maxPrefixSum", "maxSuffixSum"),
            "min": ("minSubarraySum", "minPrefixSum", "minSuffixSum")}
SIDES = {"max": ["max"], "min": ["min"], "both": ["max", "min"]}


def pick_update(text, upd):  # keep the lines for this update (@cx: rangeChmax, @cn: rangeChmin)
    out = []
    for line in text.split("\n"):
        m = UPDATE_MARK.search(line)
        if m is None:
            out.append(line)
        elif m.group(1) == upd:
            out.append(line[:m.start()])
    return "\n".join(out)


def header(cm, upd, variant):
    chm, rng, whole = UPDATES[upd]
    cost = {chm: "log^3(N) amortized", rng: "log(N)", whole: "1", "rangeSum": "log(N)", "sumAll": "1",
            "pointGet": "log(N)", "getAll": "N"}
    cost.update({op: "log^3(N) amortized" for op in ("pointAdd", "pointAssign", "pointChmax", "pointChmin")})
    for side in SIDES[variant]:
        cost.update({op: "log(N)" for op in SIDE_OPS[side]})
    ops = sorted(cost)
    node = "e[4*N] e2[4*N] cnt[4*N] sm[4*N] melt[4*N] " + " ".join(
        f"{h}PreV[4*N] {h}PreK[4*N] {h}SufV[4*N] {h}SufK[4*N] {h}BestV[4*N] {h}BestK[4*N]" for h in SIDES[variant])
    lines = [f"{cm} @operations: {' '.join(ops)}", f"{cm} @data-structure-type: beats", f"{cm} @complexities:"]
    lines += [f"{cm}   {op}: {cost[op]}" for op in ops] + [f"{cm}   build: N", f"{cm}   note: {NOTE}"]
    lines += [f"{cm} @memory:", f"{cm}   layout: 4n-recursive", f"{cm}   node: {node}", f"{cm}   tags: none",
              f"{cm}   other: none",
              f"{cm}   note: per node: b's minimum, second minimum and their count (a pending raise is read off a "
              f"child's minimum being below its parent's), the sum, the melt, and per side the best prefix / suffix / "
              f"subarray sums with how many minimums each holds"]
    return "\n".join(lines) + "\n", ops


def main():
    written = []
    for upd in UPDATES:
        for variant in SIDES:
            hpy, ops = header("#", upd, variant)
            hcpp, _ = header("//", upd, variant)
            folder = "-".join(o for o in ops if o not in FREE_OPS)
            path = os.path.join(DIR, folder)
            os.makedirs(path, exist_ok=True)
            py = PY.replace("__SIDES__", SIDES_PY).replace("__QUERIES__", QUERIES_PY.replace("__Q__", "O(logN)"))
            write_template(os.path.join(path, "template.py"), "\n" + hpy + "\n" + pick(pick_update(py, upd), variant).lstrip("\n"))
            cpp = CPP.replace("__SIDES__", SIDES_CPP).replace("__QUERIES__", QUERIES_CPP.replace("__Q__", "O(logN)"))
            write_template(os.path.join(path, "template.cpp"), PRELUDE + hcpp + pick(pick_update(cpp, upd), variant))
            written.append(folder)
    print("\n".join(written))


if __name__ == "__main__":
    main()
