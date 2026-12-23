"""Best subarray / prefix / suffix sum of a range under adds: maxSubarraySum(l, r) (and min), maxPrefixSum(l, r),
maxSuffixSum(l, r), with rangeAdd / addAll. A plain seg tree keeps these under point updates, but an add on a whole node
changes each candidate by v times its length, so the winners move.

    python3 gen_subarray_adds.py

Three structures, each as max only, min only, and both (9 folders):

  kinetic-seg-tree   rangeAdd, addAll and point updates, O(log N) queries, while the adds keep one sign: each node keeps
                     its best prefix / suffix / subarray as lines (value, length) and the heat left before one of them
                     is overtaken; a switch of sign rebuilds, O(N). O(log^3 N) amortized per add (the proven bound).
  sqrt               rangeAdd of any sign: blocks of sqrt(N), each with the hulls (by length) of its best prefix, suffix
                     and subarray sums, the last built by divide and conquer with Minkowski sums; O(sqrt(N) log N).
  hull-tree          only addAll, any sign: every seg tree node keeps those hulls (N log N memory, built with Minkowski
                     sums); O(1) addAll, O(log^2 N) queries.

rangeSum, sumAll and pointGet ride along in all three. Lines in the code below end with a variant marker: @mx (max and
both), @mn (min and both), @b (both only), @xo (max only), @no (min only); unmarked lines go in all three. No fast.cpp
versions yet. Then run `python3 format_long_lines.py range-queries/addAll-` (from ultimate-template-tool) and
`npm run gen:range-queries` (in site/).
"""
import os

from gen_prefix_hulls import DIR, PRELUDE, pick
from note_lang import FREE_OPS, write_template

SIDES_PY = '''\
        self.sides = [self._side(1), self._side(-1)]  # the max side, then the min side (kept negated)  # @b
        self.sides = [self._side(1)]  # the max side  # @xo
        self.sides = [self._side(-1)]  # the min side (kept negated, so it takes maxes too)  # @no'''

SIDES_CPP = '''\
        for (int sg : {1, -1}) sides.push_back(Side(sg, SZ));  // the max side, then the min side (kept negated)  // @b
        sides.push_back(Side(1, SZ));  // the max side  // @xo
        sides.push_back(Side(-1, SZ));  // the min side (kept negated, so it takes maxes too)  // @no'''

QUERIES_PY = '''
    # __Q__ -- max sum of a non-empty subarray of a[l..r]  # @mx
    def maxSubarraySum(self, l, r):  # @mx
        return self._query(l, r, self.sides[0], 3)  # @mx
  # @mx
    # __Q__ -- max of a[l] + ... + a[i] over l <= i <= r  # @mx
    def maxPrefixSum(self, l, r):  # @mx
        return self._query(l, r, self.sides[0], 1)  # @mx
  # @mx
    # __Q__ -- max of a[i] + ... + a[r] over l <= i <= r  # @mx
    def maxSuffixSum(self, l, r):  # @mx
        return self._query(l, r, self.sides[0], 2)  # @mx
  # @b
    # __Q__ -- min sum of a non-empty subarray of a[l..r]  # @mn
    def minSubarraySum(self, l, r):  # @mn
        return -self._query(l, r, self.sides[-1], 3)  # @mn
  # @mn
    # __Q__ -- min of a[l] + ... + a[i] over l <= i <= r  # @mn
    def minPrefixSum(self, l, r):  # @mn
        return -self._query(l, r, self.sides[-1], 1)  # @mn
  # @mn
    # __Q__ -- min of a[i] + ... + a[r] over l <= i <= r  # @mn
    def minSuffixSum(self, l, r):  # @mn
        return -self._query(l, r, self.sides[-1], 2)  # @mn
'''

QUERIES_CPP = '''
    // __Q__ -- max sum of a non-empty subarray of a[l..r]  // @mx
    S maxSubarraySum(int l, int r) { return query(sides.front(), l, r, 3); }  // @mx
  // @mx
    // __Q__ -- max of a[l] + ... + a[i] over l <= i <= r  // @mx
    S maxPrefixSum(int l, int r) { return query(sides.front(), l, r, 1); }  // @mx
  // @mx
    // __Q__ -- max of a[i] + ... + a[r] over l <= i <= r  // @mx
    S maxSuffixSum(int l, int r) { return query(sides.front(), l, r, 2); }  // @mx
  // @b
    // __Q__ -- min sum of a non-empty subarray of a[l..r]  // @mn
    S minSubarraySum(int l, int r) { return -query(sides.back(), l, r, 3); }  // @mn
  // @mn
    // __Q__ -- min of a[l] + ... + a[i] over l <= i <= r  // @mn
    S minPrefixSum(int l, int r) { return -query(sides.back(), l, r, 1); }  // @mn
  // @mn
    // __Q__ -- min of a[i] + ... + a[r] over l <= i <= r  // @mn
    S minSuffixSum(int l, int r) { return -query(sides.back(), l, r, 2); }  // @mn
'''

# ------------------------------------------------------------------------------------------------ 1: kinetic seg tree

SIGN_DOC = '''Speed depends on the SIGNS of your adds (any sign is allowed and always correct):
  - adds that keep one sign (all >= 0, or all <= 0; 0 is free): O(log^3 N) amortized each (in practice near log^2 N)
  - each switch of sign (an add < 0 after adds > 0, or the other way): one extra O(N) rebuild
  - signs that switch often (worst: alternating): O(N) per add, so use the sqrt template instead
The tree starts set up for adds >= 0, so a first add < 0 counts as a switch. Point updates don't count toward the sign.'''

KIN_PY = '''
# Best subarray / prefix / suffix sum of any range with rangeAdd, addAll and point updates, with fast queries.
# __SIGN_DOC__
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
__SIDES__
        self._build(1, 0, n - 1, vals)

    def _side(self, sg):  # (sg, preV, preK, sufV, sufK, bestV, bestK): per node, each best's value (times sg) and length
        n4 = 4 * self.n
        return (sg, [0] * n4, [0] * n4, [0] * n4, [0] * n4, [0] * n4, [0] * n4)

    @staticmethod
    def _win(v1, k1, v2, k2, c):  # the larger line now (a tie: the one that grows faster), and when the other catches up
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

    # O(log^3 N) amortized -- a[i] += v for l <= i <= r, while your adds keep one sign; a switch of sign rebuilds, O(N)
    def rangeAdd(self, l, r, v):
        self._add(l, r, v)

    # O(log^3 N) amortized -- a[i] += v for every i, while your adds keep one sign; a switch of sign rebuilds, O(N)
    def addAll(self, v):
        self._add(0, self.n - 1, v)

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
__QUERIES__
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
'''

KIN_CPP = '''
// Best subarray / prefix / suffix sum of any range with rangeAdd, addAll and point updates, with fast queries.
// __SIGN_DOC__
// Why: each node keeps its total and its best prefix, suffix and subarray sums, each as a line: its value now and its
// length k, since adding v to every element raises a sum of length k by v * k ("heat" v times slope k). An add that
// covers a node and stays below its melt (the heat left before some best below it is overtaken by a longer one) is
// just a lazy tag; otherwise the tree goes down and re-picks. While the adds keep one sign a longer sum only gains on a
// shorter one, which bounds how often that happens; for adds of the other sign the tree is rebuilt with slopes -k. The
// min side keeps every sum negated, so it takes maxes too. T: int, long long, ...; sums are kept in S (long long for
// small T); crossing points use __int128.
template <typename T>
struct KineticSubarraySums {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    static constexpr S INF = numeric_limits<S>::max();  // a leaf's melt: nothing in it can be overtaken
    struct Side {
        int sg;  // 1: max sums; -1: min sums, kept negated
        vector<S> preV, sufV, bestV;  // per node: its best prefix / suffix / subarray sum on this side (times sg) ...
        vector<int> preK, sufK, bestK;  // ... and its length (how fast it grows per unit of heat)
        Side(int sg_, int sz) : sg(sg_), preV(sz), sufV(sz), bestV(sz), preK(sz), sufK(sz), bestK(sz) {}
    };
    int n, sgn;
    vector<S> sm, melt, heat;  // per node: its total, the heat it can take before some best below it changes, and
                               // pending heat for its children (each element gains sgn * heat)
    vector<Side> sides;  // max side first, min side last

    // O(N)
    explicit KineticSubarraySums(const vector<T>& a) : n((int)a.size()) { reset(vector<S>(a.begin(), a.end()), 1); }

    // build over vals, for adds of sign sg
    void reset(const vector<S>& vals, int sg) {
        int SZ = 4 * n;
        sgn = sg;
        sm.assign(SZ, 0), melt.assign(SZ, INF), heat.assign(SZ, 0);
        sides.clear();
__SIDES__
        build(1, 0, n - 1, vals);
    }

    // the larger of two lines (v1, k1), (v2, k2) now (a tie: the one that grows faster), into (v, k); returns the heat
    // at which the other catches up
    static S win(S v1, int k1, S v2, int k2, int c, S& v, int& k) {
        if (v1 < v2 || (v1 == v2 && c * k1 < c * k2)) swap(v1, v2), swap(k1, k2);
        v = v1, k = k1;
        int d = c * (k2 - k1);  // how much faster the loser grows per unit of heat
        if (d <= 0) return INF;
        __int128 t = ((__int128)v1 - v2 + d - 1) / d;
        return t >= (__int128)INF ? INF : S(t);
    }

    void leaf(int x, S v) {
        sm[x] = v, melt[x] = INF;
        for (Side& sd : sides) sd.preV[x] = sd.sufV[x] = sd.bestV[x] = sd.sg * v, sd.preK[x] = sd.sufK[x] = sd.bestK[x] = 1;
    }

    void build(int x, int tl, int tr, const vector<S>& vals) {
        if (tl == tr) return leaf(x, vals[tl]);
        int tm = (tl + tr) / 2;
        build(2 * x, tl, tm, vals), build(2 * x + 1, tm + 1, tr, vals);
        pull(x, tl, tr);
    }

    // every element under x (len of them) gains sgn * h
    void apply(int x, int len, S h) {
        sm[x] += S(sgn) * h * len;
        for (Side& sd : sides) {
            S c = S(sd.sg * sgn) * h;
            sd.preV[x] += c * sd.preK[x], sd.sufV[x] += c * sd.sufK[x], sd.bestV[x] += c * sd.bestK[x];
        }
        if (melt[x] != INF) melt[x] -= h;
        heat[x] += h;
    }

    void push(int x, int tl, int tr) {
        if (!heat[x]) return;
        int tm = (tl + tr) / 2;
        apply(2 * x, tm - tl + 1, heat[x]), apply(2 * x + 1, tr - tm, heat[x]);
        heat[x] = 0;
    }

    void pull(int x, int tl, int tr) {
        int L = 2 * x, R = 2 * x + 1, tm = (tl + tr) / 2;
        sm[x] = sm[L] + sm[R];
        S m = min(melt[L], melt[R]);
        for (Side& sd : sides) {
            int c = sd.sg * sgn, k;
            S v;
            // best prefix: one inside L, or all of L then a prefix of R
            m = min(m, win(sd.preV[L], sd.preK[L], sd.sg * sm[L] + sd.preV[R], tm - tl + 1 + sd.preK[R], c, sd.preV[x], sd.preK[x]));
            // best suffix: one inside R, or a suffix of L then all of R
            m = min(m, win(sd.sufV[R], sd.sufK[R], sd.sg * sm[R] + sd.sufV[L], tr - tm + sd.sufK[L], c, sd.sufV[x], sd.sufK[x]));
            // best subarray: inside L, inside R, or a suffix of L then a prefix of R
            m = min(m, win(sd.bestV[L], sd.bestK[L], sd.bestV[R], sd.bestK[R], c, v, k));
            m = min(m, win(v, k, sd.sufV[L] + sd.preV[R], sd.sufK[L] + sd.preK[R], c, sd.bestV[x], sd.bestK[x]));
        }
        melt[x] = m;
    }

    // every element on l..r gains sgn * h (h >= 0)
    void heatUp(int x, int tl, int tr, int l, int r, S h) {
        if (r < tl || tr < l) return;
        if (l <= tl && tr <= r && h < melt[x]) return apply(x, tr - tl + 1, h);  // (no best below x changes)
        push(x, tl, tr);  // (a leaf never gets here: its melt is infinite)
        int tm = (tl + tr) / 2;
        heatUp(2 * x, tl, tm, l, r, h), heatUp(2 * x + 1, tm + 1, tr, l, r, h);
        pull(x, tl, tr);
    }

    // a[i] = v
    void set(int x, int tl, int tr, int i, S v) {
        if (tl == tr) return leaf(x, v);
        push(x, tl, tr);
        int tm = (tl + tr) / 2;
        if (i <= tm) set(2 * x, tl, tm, i, v);
        else set(2 * x + 1, tm + 1, tr, i, v);
        pull(x, tl, tr);
    }

    struct Agg {
        S sum, pre, suf, best;  // total, best prefix, best suffix, best subarray (on one side, times sg)
    };

    // the aggregate of l..r on side sd
    Agg agg(const Side& sd, int x, int tl, int tr, int l, int r) {
        if (l <= tl && tr <= r) return {sm[x], sd.preV[x], sd.sufV[x], sd.bestV[x]};
        push(x, tl, tr);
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

    void addRange(int l, int r, S v) {
        if (v == 0) return;
        if ((v > 0) != (sgn > 0)) {  // the other sign: rebuild with flipped slopes, O(N)
            vector<T> all = getAll();
            reset(vector<S>(all.begin(), all.end()), -sgn);
        }
        heatUp(1, 0, n - 1, l, r, v > 0 ? v : -v);
    }

    // O(log^3 N) amortized -- a[i] += v for l <= i <= r, while your adds keep one sign; a switch of sign rebuilds, O(N)
    void rangeAdd(int l, int r, T v) { addRange(l, r, v); }

    // O(log^3 N) amortized -- a[i] += v for every i, while your adds keep one sign; a switch of sign rebuilds, O(N)
    void addAll(T v) { addRange(0, n - 1, v); }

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
__QUERIES__
    void values(int x, int tl, int tr, vector<T>& out) {
        if (tl == tr) {
            out.push_back(T(sm[x]));
            return;
        }
        push(x, tl, tr);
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

# ------------------------------------------------------------------------------------------------ 2: sqrt blocks

SQRT_PY = '''
# Best subarray / prefix / suffix sum of any range with rangeAdd, addAll and point updates, adds of any sign.
# Why: blocks of about sqrt(N) / 4. If a block's elements all gain t, its best sum of length k gains t * k, so the block's
# best subarray sum is the max over k of best[k] + t * k: the upper hull of the points (k, best[k]) answers that by
# binary search for any t. Each block keeps that hull for its prefixes, suffixes and subarrays; the subarray hull comes
# from splitting the block in two: its best of each length is in the left half, in the right half, or a suffix of the
# left plus a prefix of the right, and the hull of that last part is the Minkowski sum of the two halves' hulls. An add
# tags the blocks it covers whole and rebuilds the (at most two) it cuts, O(sqrt(N) log N); a query scans the cut
# blocks and asks each whole block's hulls. The min side keeps every sum negated, so it takes maxes too. Values: any
# numbers (Python ints never overflow).


class SqrtSubarraySums:
    __slots__ = ("n", "B", "A", "tag", "g", "bsum", "tot", "sides")

    # O(N log N)
    def __init__(self, arr):
        n = self.n = len(arr)
        # block length: rebuilding a block's hulls costs about 16 times more than asking them, so blocks of sqrt(N) / 4
        # balance adds against queries; make it bigger if you mostly query, smaller if you mostly add
        self.B = B = max(1, isqrt(n) // 4)
        self.A = list(arr)
        nb = (n + B - 1) // B
        self.tag = [0] * nb  # pending add of each block: a[i] = A[i] + tag[b] + g
        self.g = 0  # pending add of every block (addAll)
        self.bsum = [0] * nb  # each block's sum of A
        self.tot = sum(arr)
__SIDES__
        for b in range(nb):
            self._rebuild(b)

    def _side(self, sg):  # (sg, pre, suf, best): per block, the upper hull of (length, best sum of that length, times sg)
        nb = len(self.tag)
        return (sg, [None] * nb, [None] * nb, [None] * nb)

    @staticmethod
    def _hull(pts):  # the upper hull of points (k, v) sorted by k (for equal k, the last one counts)
        h = []
        for k, v in pts:
            if h and h[-1][0] == k:
                h.pop()
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (v - h[-2][1]) - (h[-1][1] - h[-2][1]) * (k - h[-2][0]) >= 0:
                h.pop()
            h.append((k, v))
        return h

    @staticmethod
    def _mink(P, Q):  # the Minkowski sum of two upper hulls: take the steeper next edge of the two each step
        i = j = 0
        out = [(P[0][0] + Q[0][0], P[0][1] + Q[0][1])]
        while i < len(P) - 1 or j < len(Q) - 1:
            if j == len(Q) - 1 or i < len(P) - 1 and \\
                    (P[i + 1][1] - P[i][1]) * (Q[j + 1][0] - Q[j][0]) >= (Q[j + 1][1] - Q[j][1]) * (P[i + 1][0] - P[i][0]):
                i += 1
            else:
                j += 1
            out.append((P[i][0] + Q[j][0], P[i][1] + Q[j][1]))
        return out

    def _best(self, P, lo, hi):  # the subarray hull of elements lo..hi-1 (P: prefix sums), split in two halves
        if hi - lo == 1:
            return [(1, P[hi] - P[lo])]
        m = (lo + hi) // 2
        suf = self._hull([(k, P[m] - P[m - k]) for k in range(1, m - lo + 1)])  # suffixes of the left half
        pre = self._hull([(k, P[m + k] - P[m]) for k in range(1, hi - m + 1)])  # prefixes of the right half
        return self._hull(sorted(self._best(P, lo, m) + self._best(P, m, hi) + self._mink(suf, pre)))

    @staticmethod
    def _peak(h, u):  # max of v + u * k over the hull h
        lo, hi = 0, len(h) - 1
        while lo < hi:  # along the hull the value gets better, then stops: find where
            m = (lo + hi) // 2
            if h[m + 1][1] - h[m][1] + u * (h[m + 1][0] - h[m][0]) > 0:
                lo = m + 1
            else:
                hi = m
        return h[lo][1] + u * h[lo][0]

    def _rebuild(self, b):  # fold block b's tag into A, then redo its sum and hulls
        A, B = self.A, self.B
        st, en = b * B, min(self.n, (b + 1) * B)
        t = self.tag[b]
        if t:
            for i in range(st, en):
                A[i] += t
            self.tag[b] = 0
        self.bsum[b] = sum(A[st:en])
        for sg, pre, suf, best in self.sides:
            P, m = [0], en - st  # P: prefix sums of the block on this side
            for i in range(st, en):
                P.append(P[-1] + sg * A[i])
            pre[b] = self._hull([(k, P[k]) for k in range(1, m + 1)])
            suf[b] = self._hull([(k, P[m] - P[m - k]) for k in range(1, m + 1)])
            best[b] = self._best(P, 0, m)

    def _at(self, i):  # a[i] now
        return self.A[i] + self.tag[i // self.B] + self.g

    def _block(self, b, side):  # block b's (total, best prefix, best suffix, best subarray) on this side, now
        sg, pre, suf, best = side
        t = self.tag[b] + self.g
        u = sg * t
        length = min(self.n, (b + 1) * self.B) - b * self.B
        return sg * (self.bsum[b] + t * length), self._peak(pre[b], u), self._peak(suf[b], u), self._peak(best[b], u)

    def _query(self, l, r, side, k):  # best prefix (k 1), suffix (2) or subarray (3) sum of l..r on this side
        sg, B = side[0], self.B
        bl, br = l // B, r // B
        if k == 2:  # a suffix: walk from the right
            order = [("e", i) for i in range(r, max(l, br * B) - 1, -1)]
            if bl < br:
                order += [("b", b) for b in range(br - 1, bl, -1)] + [("e", i) for i in range((bl + 1) * B - 1, l - 1, -1)]
        else:
            order = [("e", i) for i in range(l, min(r, (bl + 1) * B - 1) + 1)]
            if bl < br:
                order += [("b", b) for b in range(bl + 1, br)] + [("e", i) for i in range(br * B, r + 1)]
        res = cur = NEG  # cur: the best sum ending here (Kadane)
        acc = 0  # the sum so far
        for kind, i in order:
            if kind == "e":
                x = sg * self._at(i)
                cur = max(x, cur + x)
                acc += x
                res = max(res, cur if k == 3 else acc)
            else:
                s, p, su, bt = self._block(i, side)
                if k == 3:
                    res = max(res, bt, cur + p)
                    cur = max(su, cur + s)
                else:
                    res = max(res, acc + (p if k == 1 else su))
                    acc += s
        return res

    def _setPoint(self, i, v):  # a[i] = v
        cur = self._at(i)
        self.A[i] += v - cur
        self.tot += v - cur
        self._rebuild(i // self.B)

    # O(sqrt(N)*log(N)) -- a[i] += v for l <= i <= r (any sign)
    def rangeAdd(self, l, r, v):
        A, B = self.A, self.B
        bl, br = l // B, r // B
        self.tot += v * (r - l + 1)
        for b in {bl, br}:  # the cut blocks: change A itself, then rebuild them
            for i in range(max(l, b * B), min(r + 1, (b + 1) * B)):
                A[i] += v
            self._rebuild(b)
        for b in range(bl + 1, br):  # covered whole
            self.tag[b] += v

    # O(1) -- a[i] += v for every i (any sign)
    def addAll(self, v):
        self.g += v
        self.tot += v * self.n

    # O(sqrt(N)*log(N)) -- a[i] += v
    def pointAdd(self, i, v):
        self._setPoint(i, self._at(i) + v)

    # O(sqrt(N)*log(N)) -- a[i] = v
    def pointAssign(self, i, v):
        self._setPoint(i, v)

    # O(sqrt(N)*log(N)) -- a[i] = max(a[i], v)
    def pointChmax(self, i, v):
        if v > self._at(i):
            self._setPoint(i, v)

    # O(sqrt(N)*log(N)) -- a[i] = min(a[i], v)
    def pointChmin(self, i, v):
        if v < self._at(i):
            self._setPoint(i, v)

    # O(1) -- a[i]
    def pointGet(self, i):
        return self._at(i)

    # O(sqrt(N)) -- a[l] + ... + a[r]
    def rangeSum(self, l, r):
        B = self.B
        bl, br = l // B, r // B
        if bl == br:
            return sum(self._at(i) for i in range(l, r + 1))
        res = sum(self._at(i) for i in range(l, (bl + 1) * B)) + sum(self._at(i) for i in range(br * B, r + 1))
        for b in range(bl + 1, br):
            res += self.bsum[b] + (self.tag[b] + self.g) * B
        return res

    # O(1) -- a[0] + ... + a[n - 1]
    def sumAll(self):
        return self.tot
__QUERIES__
    # O(N) -- the whole array as it is now
    def getAll(self):
        return [self._at(i) for i in range(self.n)]


NEG = float("-inf")  # below every sum
'''

SQRT_CPP = '''
// Best subarray / prefix / suffix sum of any range with rangeAdd, addAll and point updates, adds of any sign.
// Why: blocks of about sqrt(N) / 4. If a block's elements all gain t, its best sum of length k gains t * k, so the block's
// best subarray sum is the max over k of best[k] + t * k: the upper hull of the points (k, best[k]) answers that by
// binary search for any t. Each block keeps that hull for its prefixes, suffixes and subarrays; the subarray hull comes
// from splitting the block in two: its best of each length is in the left half, in the right half, or a suffix of the
// left plus a prefix of the right, and the hull of that last part is the Minkowski sum of the two halves' hulls. An add
// tags the blocks it covers whole and rebuilds the (at most two) it cuts, O(sqrt(N) log N); a query scans the cut
// blocks and asks each whole block's hulls. The min side keeps every sum negated, so it takes maxes too. Block b's
// hulls are stored in place, from index b * B. T: int, long long, ...; sums are kept in S (long long for small T);
// hull tests use __int128.
template <typename T>
struct SqrtSubarraySums {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    using Pt = pair<int, S>;  // a hull point: (length, best sum of that length on one side)
    struct Side {
        int sg;  // 1: max sums; -1: min sums, kept negated
        vector<Pt> pre, suf, best;  // block b's prefix / suffix / subarray hulls, from index b * B ...
        vector<int> preLen, sufLen, bestLen;  // ... and their sizes
        Side(int sg_, int n, int nb) : sg(sg_), pre(n), suf(n), best(n), preLen(nb), sufLen(nb), bestLen(nb) {}
    };
    int n, B, nb;
    vector<S> A, tag, bsum;  // a[i] = A[i] + tag[b] + g; bsum: each block's sum of A
    S g = 0, tot = 0;  // pending add of every block (addAll); the whole sum
    vector<Side> sides;  // max side first, min side last

    // O(N log N)
    explicit SqrtSubarraySums(const vector<T>& a) : n((int)a.size()), A(a.begin(), a.end()) {
        // block length: rebuilding a block's hulls costs about 16 times more than asking them, so blocks of sqrt(N) / 4
        // balance adds against queries; make it bigger if you mostly query, smaller if you mostly add
        B = max(1, (int)sqrt((double)n) / 4);
        nb = (n + B - 1) / B;
        tag.assign(nb, 0), bsum.assign(nb, 0);
        for (S x : A) tot += x;
        for (int sg : {1, -1}) sides.push_back(Side(sg, n, nb));  // the max side, then the min side (kept negated)  // @b
        sides.push_back(Side(1, n, nb));  // the max side  // @xo
        sides.push_back(Side(-1, n, nb));  // the min side (kept negated, so it takes maxes too)  // @no
        for (int b = 0; b < nb; b++) rebuild(b);
    }

    // the upper hull of points sorted by length (for equal lengths, the last one counts)
    static vector<Pt> hullOf(const vector<Pt>& pts) {
        vector<Pt> h;
        for (const Pt& q : pts) {
            if (!h.empty() && h.back().first == q.first) h.pop_back();
            while (h.size() >= 2) {
                const Pt &a = h[h.size() - 2], &b = h.back();
                __int128 cr = (__int128)(b.first - a.first) * (q.second - a.second) - (__int128)(b.second - a.second) * (q.first - a.first);
                if (cr >= 0) h.pop_back();
                else break;
            }
            h.push_back(q);
        }
        return h;
    }

    // the Minkowski sum of two upper hulls: take the steeper next edge of the two each step
    static vector<Pt> mink(const vector<Pt>& P, const vector<Pt>& Q) {
        size_t i = 0, j = 0;
        vector<Pt> out{{P[0].first + Q[0].first, P[0].second + Q[0].second}};
        while (i + 1 < P.size() || j + 1 < Q.size()) {
            if (j + 1 == Q.size() || (i + 1 < P.size() && (__int128)(P[i + 1].second - P[i].second) * (Q[j + 1].first - Q[j].first) >=
                                                             (__int128)(Q[j + 1].second - Q[j].second) * (P[i + 1].first - P[i].first)))
                i++;
            else j++;
            out.push_back({P[i].first + Q[j].first, P[i].second + Q[j].second});
        }
        return out;
    }

    vector<Pt> buf, tmp, tmp2;  // scratch for building hulls (reused, so a rebuild allocates nothing)
    vector<S> P;  // scratch: prefix sums of the block being rebuilt, on one side

    // add q to the hull being built at buf[from..] (points come by length; for equal lengths, the last one counts)
    void addPt(size_t from, Pt q) {
        if (buf.size() > from && buf.back().first == q.first) buf.pop_back();
        while (buf.size() >= from + 2) {
            const Pt &a = buf[buf.size() - 2], &b = buf.back();
            __int128 cr = (__int128)(b.first - a.first) * (q.second - a.second) - (__int128)(b.second - a.second) * (q.first - a.first);
            if (cr >= 0) buf.pop_back();
            else break;
        }
        buf.push_back(q);
    }

    // append to buf the subarray hull of elements lo..hi-1 (from P), split in two halves; returns where it starts
    size_t best(int lo, int hi) {
        size_t a = buf.size();
        if (hi - lo == 1) {
            buf.push_back({1, P[hi] - P[lo]});
            return a;
        }
        int m = (lo + hi) / 2;
        best(lo, m);
        size_t b = buf.size();
        best(m, hi);
        size_t c = buf.size();
        for (int k = 1; k <= m - lo; k++) addPt(c, {k, P[m] - P[m - k]});  // suffixes of the left half
        size_t d = buf.size();
        for (int k = 1; k <= hi - m; k++) addPt(d, {k, P[m + k] - P[m]});  // prefixes of the right half
        size_t e = buf.size(), i = c, j = d;
        buf.push_back({buf[i].first + buf[j].first, buf[i].second + buf[j].second});  // their Minkowski sum: take
        while (i + 1 < d || j + 1 < e) {  // the steeper next edge of the two each step
            if (j + 1 == e || (i + 1 < d && (__int128)(buf[i + 1].second - buf[i].second) * (buf[j + 1].first - buf[j].first) >=
                                                (__int128)(buf[j + 1].second - buf[j].second) * (buf[i + 1].first - buf[i].first)))
                i++;
            else j++;
            buf.push_back({buf[i].first + buf[j].first, buf[i].second + buf[j].second});
        }
        tmp.clear(), tmp2.clear();  // the left half's, the right half's and the Minkowski sum's points, by length
        merge(buf.begin() + a, buf.begin() + b, buf.begin() + b, buf.begin() + c, back_inserter(tmp));
        merge(tmp.begin(), tmp.end(), buf.begin() + e, buf.end(), back_inserter(tmp2));
        buf.resize(a);
        for (const Pt& q : tmp2) addPt(a, q);
        return a;
    }

    // max of v + u * k over the hull stored at h[off .. off + len)
    static S peak(const vector<Pt>& h, int off, int len, S u) {
        int lo = off, hi = off + len - 1;
        while (lo < hi) {  // along the hull the value gets better, then stops: find where
            int m = (lo + hi) / 2;
            if (h[m + 1].second - h[m].second + u * (h[m + 1].first - h[m].first) > 0) lo = m + 1;
            else hi = m;
        }
        return h[lo].second + u * h[lo].first;
    }

    // fold block b's tag into A, then redo its sum and hulls
    void rebuild(int b) {
        int st = b * B, en = min(n, (b + 1) * B);
        bsum[b] = 0;
        for (int i = st; i < en; i++) A[i] += tag[b], bsum[b] += A[i];
        tag[b] = 0;
        for (Side& sd : sides) {
            int m = en - st;
            P.assign(1, 0);
            for (int i = st; i < en; i++) P.push_back(P.back() + sd.sg * A[i]);
            buf.clear();
            for (int k = 1; k <= m; k++) addPt(0, {k, P[k]});
            copy(buf.begin(), buf.end(), sd.pre.begin() + st), sd.preLen[b] = (int)buf.size();
            buf.clear();
            for (int k = 1; k <= m; k++) addPt(0, {k, P[m] - P[m - k]});
            copy(buf.begin(), buf.end(), sd.suf.begin() + st), sd.sufLen[b] = (int)buf.size();
            buf.clear();
            best(0, m);
            copy(buf.begin(), buf.end(), sd.best.begin() + st), sd.bestLen[b] = (int)buf.size();
        }
    }

    S at(int i) const { return A[i] + tag[i / B] + g; }  // a[i] now

    // best prefix (k 1), suffix (2) or subarray (3) sum of l..r on side sd
    S query(const Side& sd, int l, int r, int k) const {
        int bl = l / B, br = r / B;
        bool any = false;
        S res = 0, cur = 0, acc = 0;  // cur: the best sum ending here (Kadane); acc: the sum so far
        auto take = [&](S v) {
            if (!any || v > res) res = v;
        };
        auto elem = [&](int i) {
            S x = sd.sg * at(i);
            cur = any ? max(x, cur + x) : x;
            acc += x;
            take(k == 3 ? cur : acc);
            any = true;
        };
        auto block = [&](int b) {
            S t = tag[b] + g, u = sd.sg * t;
            int st = b * B;
            S s = sd.sg * (bsum[b] + t * (min(n, st + B) - st));
            S p = peak(sd.pre, st, sd.preLen[b], u), su = peak(sd.suf, st, sd.sufLen[b], u);
            if (k == 3) {
                take(peak(sd.best, st, sd.bestLen[b], u));
                take(cur + p);  // (a whole block always comes after some element)
                cur = max(su, cur + s);
            } else {
                take(acc + (k == 1 ? p : su));
                acc += s;
            }
        };
        if (k == 2) {  // a suffix: walk from the right
            for (int i = r; i >= max(l, br * B); i--) elem(i);
            if (bl < br) {
                for (int b = br - 1; b > bl; b--) block(b);
                for (int i = (bl + 1) * B - 1; i >= l; i--) elem(i);
            }
        } else {
            for (int i = l; i <= min(r, (bl + 1) * B - 1); i++) elem(i);
            if (bl < br) {
                for (int b = bl + 1; b < br; b++) block(b);
                for (int i = br * B; i <= r; i++) elem(i);
            }
        }
        return res;
    }

    // a[i] = v
    void setPoint(int i, S v) {
        S cur = at(i);
        A[i] += v - cur, tot += v - cur;
        rebuild(i / B);
    }

    // O(sqrt(N)*log(N)) -- a[i] += v for l <= i <= r (any sign)
    void rangeAdd(int l, int r, T v) {
        int bl = l / B, br = r / B;
        tot += S(v) * (r - l + 1);
        auto cut = [&](int b) {  // a cut block: change A itself, then rebuild it
            for (int i = max(l, b * B); i < min(r + 1, (b + 1) * B); i++) A[i] += v;
            rebuild(b);
        };
        cut(bl);
        if (br != bl) cut(br);
        for (int b = bl + 1; b < br; b++) tag[b] += v;  // covered whole
    }

    // O(1) -- a[i] += v for every i (any sign)
    void addAll(T v) { g += v, tot += S(v) * n; }

    // O(sqrt(N)*log(N)) -- a[i] += v
    void pointAdd(int i, T v) { setPoint(i, at(i) + v); }

    // O(sqrt(N)*log(N)) -- a[i] = v
    void pointAssign(int i, T v) { setPoint(i, v); }

    // O(sqrt(N)*log(N)) -- a[i] = max(a[i], v)
    void pointChmax(int i, T v) {
        if (v > at(i)) setPoint(i, v);
    }

    // O(sqrt(N)*log(N)) -- a[i] = min(a[i], v)
    void pointChmin(int i, T v) {
        if (v < at(i)) setPoint(i, v);
    }

    // O(1) -- a[i]
    T pointGet(int i) const { return T(at(i)); }

    // O(sqrt(N)) -- a[l] + ... + a[r]
    S rangeSum(int l, int r) const {
        int bl = l / B, br = r / B;
        S res = 0;
        if (bl == br) {
            for (int i = l; i <= r; i++) res += at(i);
            return res;
        }
        for (int i = l; i < (bl + 1) * B; i++) res += at(i);
        for (int b = bl + 1; b < br; b++) res += bsum[b] + (tag[b] + g) * B;
        for (int i = br * B; i <= r; i++) res += at(i);
        return res;
    }

    // O(1) -- a[0] + ... + a[n - 1]
    S sumAll() const { return tot; }
__QUERIES__
    // O(N) -- the whole array as it is now
    vector<T> getAll() const {
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = T(at(i));
        return out;
    }
};
'''

# ------------------------------------------------------------------------------------------------ 3: hull per node

TREE_PY = '''
# Best subarray / prefix / suffix sum of any range with addAll (any sign): O(1) adds, O(log^2 N) queries.
# Why: if every element gained t, a sum of length k gained t * k, so a node's best subarray sum is the max over k of
# best[k] + t * k: the upper hull of the points (k, best[k]) answers that by binary search for any t. Every seg tree node
# keeps that hull, built from its children: its best of each length is in the left child, in the right child, or a
# suffix of the left plus a prefix of the right, and the hull of that last part is the Minkowski sum of the children's
# suffix and prefix hulls. A prefix of a node ending at j is Q[j] - Q[start] (Q: prefix sums of the array you built
# with), so its prefix hull is the hull of the points (j, Q[j]); the suffix hull uses (j, -Q[j]). A query splits l..r
# into O(log N) nodes and asks each one's hulls. Node x at level s keeps its hulls in level s's lists, from index
# (its first index). The min side keeps every sum negated, so it takes maxes too. Values: any numbers (Python ints never
# overflow).


class SubarraySumHullTree:
    __slots__ = ("n", "size", "log", "Q", "t", "sides")

    # O(N log N)
    def __init__(self, arr):
        n = self.n = len(arr)
        size, log = 1, 0
        while size < n:
            size *= 2
            log += 1
        self.size, self.log = size, log
        self.Q = Q = [0] * (n + 1)  # Q[j] = arr[0] + ... + arr[j - 1]
        for i, v in enumerate(arr):
            Q[i + 1] = Q[i] + v
        self.t = 0  # the total of every addAll so far
__SIDES__
        for side in self.sides:
            self._build(side)

    def _side(self, sg):  # (sg, preJ, sufJ, bestK, bestV, preC, sufC, bestC): per level the hull points, per node counts
        L, n, nodes = self.log + 1, self.n, 2 * self.size
        return (sg, [[0] * n for _ in range(L)], [[0] * n for _ in range(L)], [[0] * n for _ in range(L)],
                [[0] * n for _ in range(L)], [0] * nodes, [0] * nodes, [0] * nodes)

    @staticmethod
    def _hull(pts):  # the upper hull of points (k, v) sorted by k (for equal k, the last one counts)
        h = []
        for k, v in pts:
            if h and h[-1][0] == k:
                h.pop()
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (v - h[-2][1]) - (h[-1][1] - h[-2][1]) * (k - h[-2][0]) >= 0:
                h.pop()
            h.append((k, v))
        return h

    @staticmethod
    def _mink(P, Q):  # the Minkowski sum of two upper hulls: take the steeper next edge of the two each step
        i = j = 0
        out = [(P[0][0] + Q[0][0], P[0][1] + Q[0][1])]
        while i < len(P) - 1 or j < len(Q) - 1:
            if j == len(Q) - 1 or i < len(P) - 1 and \\
                    (P[i + 1][1] - P[i][1]) * (Q[j + 1][0] - Q[j][0]) >= (Q[j + 1][1] - Q[j][1]) * (P[i + 1][0] - P[i][0]):
                i += 1
            else:
                j += 1
            out.append((P[i][0] + Q[j][0], P[i][1] + Q[j][1]))
        return out

    def _hullJ(self, lo, hi, w):  # the upper hull of the points (j, w * Q[j]) for lo <= j <= hi, as a list of j
        Q, h = self.Q, []
        for j in range(lo, hi + 1):
            while len(h) >= 2 and (h[-1] - h[-2]) * (w * Q[j] - w * Q[h[-2]]) - (w * Q[h[-1]] - w * Q[h[-2]]) * (j - h[-2]) >= 0:
                h.pop()
            h.append(j)
        return h

    def _build(self, side):
        sg, preJ, sufJ, bestK, bestV, preC, sufC, bestC = side
        size, n, Q = self.size, self.n, self.Q
        hull, mink = self._hull, self._mink
        for s in range(self.log + 1):
            for x in range(size >> s, (2 * size) >> s):
                st = (x << s) - size
                if st >= n:
                    continue
                en = min(st + (1 << s), n) - 1
                p = self._hullJ(st + 1, en + 1, sg)  # prefixes st..j-1: Q[j] - Q[st]
                q = self._hullJ(st, en, -sg)  # suffixes j..en: Q[en + 1] - Q[j]
                preJ[s][st:st + len(p)], preC[x] = p, len(p)
                sufJ[s][st:st + len(q)], sufC[x] = q, len(q)
                if s == 0:
                    best = [(1, sg * (Q[st + 1] - Q[st]))]
                elif st + (1 << (s - 1)) >= n:  # nothing on the right: the left child's hull
                    c = bestC[2 * x]
                    best = list(zip(bestK[s - 1][st:st + c], bestV[s - 1][st:st + c]))
                else:  # the left child's, the right child's, and (a suffix of the left) + (a prefix of the right)
                    m, c = st + (1 << (s - 1)), bestC[2 * x]
                    left = list(zip(bestK[s - 1][st:st + c], bestV[s - 1][st:st + c]))
                    c = bestC[2 * x + 1]
                    right = list(zip(bestK[s - 1][m:m + c], bestV[s - 1][m:m + c]))
                    sJ = sufJ[s - 1][st:st + sufC[2 * x]]
                    sufs = [(m - j, sg * (Q[m] - Q[j])) for j in reversed(sJ)]  # by length, shortest first
                    pJ = preJ[s - 1][m:m + preC[2 * x + 1]]
                    pres = [(j - m, sg * (Q[j] - Q[m])) for j in pJ]
                    best = hull(sorted(left + right + mink(sufs, pres)))
                bestK[s][st:st + len(best)] = [k for k, _ in best]
                bestV[s][st:st + len(best)] = [v for _, v in best]
                bestC[x] = len(best)

    def _peakJ(self, J, lo, hi, w, u):  # max of w * Q[j] + u * j over the hull points J[lo..hi]
        Q = self.Q
        while lo < hi:  # along the hull the value gets better, then stops: find where
            m = (lo + hi) // 2
            i, j = J[m], J[m + 1]
            if w * (Q[j] - Q[i]) + u * (j - i) > 0:
                lo = m + 1
            else:
                hi = m
        j = J[lo]
        return w * Q[j] + u * j

    def _node(self, x, s, side):  # node x's (total, best prefix, best suffix, best subarray on this side), now
        sg, preJ, sufJ, bestK, bestV, preC, sufC, bestC = side
        Q, t = self.Q, self.t
        st = (x << s) - self.size
        en = st + (1 << s) - 1
        u = sg * t
        pre = self._peakJ(preJ[s], st, st + preC[x] - 1, sg, u) - sg * Q[st] - u * st
        suf = sg * Q[en + 1] + u * (en + 1) + self._peakJ(sufJ[s], st, st + sufC[x] - 1, -sg, -u)
        K, V = bestK[s], bestV[s]
        lo, hi = st, st + bestC[x] - 1
        while lo < hi:
            m = (lo + hi) // 2
            if V[m + 1] - V[m] + u * (K[m + 1] - K[m]) > 0:
                lo = m + 1
            else:
                hi = m
        return Q[en + 1] - Q[st] + t * (en + 1 - st), pre, suf, V[lo] + u * K[lo]

    def _query(self, l, r, side, k):  # best prefix (k 1), suffix (2) or subarray (3) sum of l..r on this side
        sg, size = side[0], self.size
        left, right = [], []
        lo, hi, s = l + size, r + size + 1, 0
        while lo < hi:  # the O(log N) nodes covering l..r, left to right
            if lo & 1:
                left.append((lo, s))
                lo += 1
            if hi & 1:
                hi -= 1
                right.append((hi, s))
            lo, hi, s = lo >> 1, hi >> 1, s + 1
        res = None
        for x, s in left + right[::-1]:
            g = self._node(x, s, side)
            res = g if res is None else (res[0] + g[0], max(res[1], sg * res[0] + g[1]), max(g[2], sg * g[0] + res[2]),
                                         max(res[3], g[3], res[2] + g[1]))
        return res[k]

    # O(1) -- a[i] += v for every i (any sign)
    def addAll(self, v):
        self.t += v

    # O(1) -- a[i]
    def pointGet(self, i):
        return self.Q[i + 1] - self.Q[i] + self.t

    # O(1) -- a[l] + ... + a[r]
    def rangeSum(self, l, r):
        return self.Q[r + 1] - self.Q[l] + self.t * (r - l + 1)

    # O(1) -- a[0] + ... + a[n - 1]
    def sumAll(self):
        return self.Q[self.n] + self.t * self.n
__QUERIES__
    # O(N) -- the whole array as it is now
    def getAll(self):
        return [self.Q[i + 1] - self.Q[i] + self.t for i in range(self.n)]
'''

TREE_CPP = '''
// Best subarray / prefix / suffix sum of any range with addAll (any sign): O(1) adds, O(log^2 N) queries.
// Why: if every element gained t, a sum of length k gained t * k, so a node's best subarray sum is the max over k of
// best[k] + t * k: the upper hull of the points (k, best[k]) answers that by binary search for any t. Every seg tree node
// keeps that hull, built from its children: its best of each length is in the left child, in the right child, or a
// suffix of the left plus a prefix of the right, and the hull of that last part is the Minkowski sum of the children's
// suffix and prefix hulls. A prefix of a node ending at j is Q[j] - Q[start] (Q: prefix sums of the array you built
// with), so its prefix hull is the hull of the points (j, Q[j]); the suffix hull uses (j, -Q[j]). A query splits l..r
// into O(log N) nodes and asks each one's hulls. Node x at level s keeps its hulls in level s's arrays, from index (its
// first index). The min side keeps every sum negated, so it takes maxes too. T: int, long long, ...; sums are kept in S
// (long long for small T); hull tests use __int128.
template <typename T>
struct SubarraySumHullTree {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    using Pt = pair<int, S>;  // a hull point: (length, best sum of that length on one side)
    struct Side {
        int sg;  // 1: max sums; -1: min sums, kept negated
        vector<vector<int>> preJ, sufJ, bestK;  // per level: prefix / suffix hull points (as j) and subarray lengths ...
        vector<vector<S>> bestV;  // ... and subarray sums
        vector<int> preC, sufC, bestC;  // per node: how many points each hull has
        Side(int sg_, int levels, int n, int nodes)
            : sg(sg_), preJ(levels, vector<int>(n)), sufJ(levels, vector<int>(n)), bestK(levels, vector<int>(n)),
              bestV(levels, vector<S>(n)), preC(nodes), sufC(nodes), bestC(nodes) {}
    };
    int n, size = 1, lg = 0;
    vector<S> Q;  // Q[j] = a[0] + ... + a[j - 1] as built
    S t = 0;  // the total of every addAll so far
    vector<Side> sides;  // max side first, min side last

    // O(N log N)
    explicit SubarraySumHullTree(const vector<T>& a) : n((int)a.size()), Q(a.size() + 1, 0) {
        while (size < n) size *= 2, lg++;
        for (int i = 0; i < n; i++) Q[i + 1] = Q[i] + a[i];
        int L = lg + 1, SZ = 2 * size;
        auto Side_ = [&](int sg) { return Side(sg, L, n, SZ); };
        for (int sg : {1, -1}) sides.push_back(Side_(sg));  // the max side, then the min side (kept negated)  // @b
        sides.push_back(Side_(1));  // the max side  // @xo
        sides.push_back(Side_(-1));  // the min side (kept negated, so it takes maxes too)  // @no
        for (Side& sd : sides) build(sd);
    }

    // the upper hull of the points (j, w * Q[j]) for lo <= j <= hi, as a list of j
    vector<int> hullJ(int lo, int hi, int w) const {
        vector<int> h;
        for (int j = lo; j <= hi; j++) {
            while (h.size() >= 2) {
                int a = h[h.size() - 2], b = h.back();
                __int128 cr = (__int128)(b - a) * (w * (Q[j] - Q[a])) - (__int128)(w * (Q[b] - Q[a])) * (j - a);
                if (cr >= 0) h.pop_back();
                else break;
            }
            h.push_back(j);
        }
        return h;
    }

    // the upper hull of points sorted by length (for equal lengths, the last one counts)
    static vector<Pt> hullOf(const vector<Pt>& pts) {
        vector<Pt> h;
        for (const Pt& q : pts) {
            if (!h.empty() && h.back().first == q.first) h.pop_back();
            while (h.size() >= 2) {
                const Pt &a = h[h.size() - 2], &b = h.back();
                __int128 cr = (__int128)(b.first - a.first) * (q.second - a.second) - (__int128)(b.second - a.second) * (q.first - a.first);
                if (cr >= 0) h.pop_back();
                else break;
            }
            h.push_back(q);
        }
        return h;
    }

    // the Minkowski sum of two upper hulls: take the steeper next edge of the two each step
    static vector<Pt> mink(const vector<Pt>& P, const vector<Pt>& R) {
        size_t i = 0, j = 0;
        vector<Pt> out{{P[0].first + R[0].first, P[0].second + R[0].second}};
        while (i + 1 < P.size() || j + 1 < R.size()) {
            if (j + 1 == R.size() || (i + 1 < P.size() && (__int128)(P[i + 1].second - P[i].second) * (R[j + 1].first - R[j].first) >=
                                                             (__int128)(R[j + 1].second - R[j].second) * (P[i + 1].first - P[i].first)))
                i++;
            else j++;
            out.push_back({P[i].first + R[j].first, P[i].second + R[j].second});
        }
        return out;
    }

    void build(Side& sd) {
        int sg = sd.sg;
        for (int s = 0; s <= lg; s++) {
            for (int x = size >> s; x < (2 * size) >> s; x++) {
                int st = (x << s) - size;
                if (st >= n) continue;
                int en = min(st + (1 << s), n) - 1;
                vector<int> p = hullJ(st + 1, en + 1, sg), q = hullJ(st, en, -sg);  // prefixes st..j-1, suffixes j..en
                copy(p.begin(), p.end(), sd.preJ[s].begin() + st), sd.preC[x] = (int)p.size();
                copy(q.begin(), q.end(), sd.sufJ[s].begin() + st), sd.sufC[x] = (int)q.size();
                vector<Pt> best;
                if (s == 0) best = {{1, sg * (Q[st + 1] - Q[st])}};
                else {
                    int m = st + (1 << (s - 1));
                    auto pts = [&](int y, int from) {  // child y's subarray hull (it starts at from, one level down)
                        vector<Pt> v;
                        for (int i = 0; i < sd.bestC[y]; i++) v.push_back({sd.bestK[s - 1][from + i], sd.bestV[s - 1][from + i]});
                        return v;
                    };
                    if (m >= n) best = pts(2 * x, st);  // nothing on the right: the left child's hull
                    else {  // the left child's, the right child's, and (a suffix of the left) + (a prefix of the right)
                        vector<Pt> sufs, pres, left = pts(2 * x, st), right = pts(2 * x + 1, m), all;
                        for (int i = sd.sufC[2 * x] - 1; i >= 0; i--) {  // by length, shortest first
                            int j = sd.sufJ[s - 1][st + i];
                            sufs.push_back({m - j, sg * (Q[m] - Q[j])});
                        }
                        for (int i = 0; i < sd.preC[2 * x + 1]; i++) {
                            int j = sd.preJ[s - 1][m + i];
                            pres.push_back({j - m, sg * (Q[j] - Q[m])});
                        }
                        vector<Pt> mk = mink(sufs, pres);
                        merge(left.begin(), left.end(), right.begin(), right.end(), back_inserter(all));
                        size_t mid = all.size();
                        all.insert(all.end(), mk.begin(), mk.end());
                        inplace_merge(all.begin(), all.begin() + mid, all.end());
                        best = hullOf(all);
                    }
                }
                for (size_t i = 0; i < best.size(); i++) sd.bestK[s][st + i] = best[i].first, sd.bestV[s][st + i] = best[i].second;
                sd.bestC[x] = (int)best.size();
            }
        }
    }

    // max of w * Q[j] + u * j over the hull points J[lo..hi]
    S peakJ(const vector<int>& J, int lo, int hi, int w, S u) const {
        while (lo < hi) {  // along the hull the value gets better, then stops: find where
            int m = (lo + hi) / 2, i = J[m], j = J[m + 1];
            if (w * (Q[j] - Q[i]) + u * (j - i) > 0) lo = m + 1;
            else hi = m;
        }
        return w * Q[J[lo]] + u * J[lo];
    }

    struct Agg {
        S sum, pre, suf, best;  // total, best prefix, best suffix, best subarray (on one side, times sg)
    };

    // node x's aggregate on side sd, now
    Agg node(const Side& sd, int x, int s) const {
        int sg = sd.sg, st = (x << s) - size, en = st + (1 << s) - 1;
        S u = sg * t;
        S pre = peakJ(sd.preJ[s], st, st + sd.preC[x] - 1, sg, u) - sg * Q[st] - u * st;
        S suf = sg * Q[en + 1] + u * (en + 1) + peakJ(sd.sufJ[s], st, st + sd.sufC[x] - 1, -sg, -u);
        const vector<int>& K = sd.bestK[s];
        const vector<S>& V = sd.bestV[s];
        int lo = st, hi = st + sd.bestC[x] - 1;
        while (lo < hi) {
            int m = (lo + hi) / 2;
            if (V[m + 1] - V[m] + u * (K[m + 1] - K[m]) > 0) lo = m + 1;
            else hi = m;
        }
        return {Q[en + 1] - Q[st] + t * (en + 1 - st), pre, suf, V[lo] + u * K[lo]};
    }

    // best prefix (k 1), suffix (2) or subarray (3) sum of l..r on side sd
    S query(const Side& sd, int l, int r, int k) const {
        vector<pair<int, int>> left, right;  // the O(log N) nodes covering l..r, as (node, level)
        for (int lo = l + size, hi = r + size + 1, s = 0; lo < hi; lo >>= 1, hi >>= 1, s++) {
            if (lo & 1) left.push_back({lo++, s});
            if (hi & 1) right.push_back({--hi, s});
        }
        left.insert(left.end(), right.rbegin(), right.rend());
        Agg res = node(sd, left[0].first, left[0].second);
        for (size_t i = 1; i < left.size(); i++) {
            Agg g = node(sd, left[i].first, left[i].second);
            res = {res.sum + g.sum, max(res.pre, sd.sg * res.sum + g.pre), max(g.suf, sd.sg * g.sum + res.suf),
                   max({res.best, g.best, res.suf + g.pre})};
        }
        return k == 1 ? res.pre : k == 2 ? res.suf : res.best;
    }

    // O(1) -- a[i] += v for every i (any sign)
    void addAll(T v) { t += v; }

    // O(1) -- a[i]
    T pointGet(int i) const { return T(Q[i + 1] - Q[i] + t); }

    // O(1) -- a[l] + ... + a[r]
    S rangeSum(int l, int r) const { return Q[r + 1] - Q[l] + t * (r - l + 1); }

    // O(1) -- a[0] + ... + a[n - 1]
    S sumAll() const { return Q[n] + t * n; }
__QUERIES__
    // O(N) -- the whole array as it is now
    vector<T> getAll() const {
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = T(Q[i + 1] - Q[i] + t);
        return out;
    }
};
'''

# ------------------------------------------------------------------------------------------------ headers

KIN_NOTE = ("† only while your adds keep one sign (all >= 0, or all <= 0; the tree starts set up for >= 0; point "
            "updates don't count); each switch of sign rebuilds the whole tree, O(N), so signs that switch often make "
            "every add O(N) (use the sqrt template then). log^3(N) amortized is the proven bound for kinetic trees of "
            "best subarray sums (a longer sum only gains on a shorter one, but the best prefix, suffix and subarray of "
            "a node can trade places in more ways than a single max can); in practice it runs near log^2(N). A point "
            "update does O(log N) work itself; its amortized cost counts the overtakes it can set up for later adds")

POINT = ("pointAdd", "pointAssign", "pointChmax", "pointChmin")
SIDE_OPS = {"max": ("maxSubarraySum", "maxPrefixSum", "maxSuffixSum"),
            "min": ("minSubarraySum", "minPrefixSum", "minSuffixSum")}
SIDES = {"max": ["max"], "min": ["min"], "both": ["max", "min"]}
SNAME = {"max": "max", "min": "min"}
STRUCTS = {
    "kinetic": dict(type="kinetic-seg-tree", py=KIN_PY, cpp=KIN_CPP, layout="4n-recursive", build="N", cnote=KIN_NOTE,
                    q="O(logN)", cost=dict(rangeAdd="log^3(N) amortized †", addAll="log^3(N) amortized †",
                                           point="log^3(N) amortized", pointGet="log(N)", rangeSum="log(N)",
                                           sumAll="1", q="log(N)"),
                    node=lambda s: "sm[4*N] melt[4*N] " + " ".join(
                        f"{h}PreV[4*N] {h}PreK[4*N] {h}SufV[4*N] {h}SufK[4*N] {h}BestV[4*N] {h}BestK[4*N]" for h in s),
                    tags="heat[4*N]", other="none",
                    note="per node: its total, its melt (the heat left before some best below it is overtaken), and "
                         "per side its best prefix / suffix / subarray sums with their lengths; tags: pending heat"),
    "sqrt": dict(type="sqrt", py=SQRT_PY, cpp=SQRT_CPP, layout="none", build="N*log(N)", q="O(sqrt(N)*log(N))",
                 cost=dict(rangeAdd="sqrt(N)*log(N)", addAll="1", point="sqrt(N)*log(N)", pointGet="1",
                           rangeSum="sqrt(N)", sumAll="1", q="sqrt(N)*log(N)"),
                 node=lambda s: "A[1*N] " + " ".join(f"{h}Pre[2*N] {h}Suf[2*N] {h}Best[2*N]" for h in s),
                 tags="tag[4*sqrt(N)]", other=lambda s: "bsum[4*sqrt(N)] " + " ".join(f"{h}Len[12*sqrt(N)]" for h in s),
                 note="blocks of about sqrt(N) / 4 values; per side, each block's prefix / suffix / subarray hulls as "
                      "(length, sum) points, at most one per value"),
    "tree": dict(type="hull-tree", py=TREE_PY, cpp=TREE_CPP, layout="pow2-iterative", build="N*log(N)",
                 q="O(log^2 N)", cost=dict(addAll="1", pointGet="1", rangeSum="1", sumAll="1", q="log^2(N)"),
                 node=lambda s: "Q[1*N] " + " ".join(
                     f"{h}PreJ[1*N*log(N)] {h}SufJ[1*N*log(N)] {h}BestK[1*N*log(N)] {h}BestV[1*N*log(N)] {h}Sizes[6*N]"
                     for h in s),
                 tags="none", other="none",
                 note="Q: prefix sums as built; per side and level, every node's prefix / suffix hull points (as "
                      "indices into Q) and subarray hull points (length, sum), plus per node the three hull sizes"),
}


def header(cm, key, variant):
    s = STRUCTS[key]
    c = s["cost"]
    cost = {op: c[op] for op in ("addAll", "pointGet", "rangeSum", "sumAll")}
    cost["getAll"] = "N"
    if "rangeAdd" in c:
        cost["rangeAdd"] = c["rangeAdd"]
        cost.update({op: c["point"] for op in POINT})
    for side in SIDES[variant]:
        cost.update({op: c["q"] for op in SIDE_OPS[side]})
    ops = sorted(cost)
    names = [SNAME[side] for side in SIDES[variant]]
    lines = [f"{cm} @operations: {' '.join(ops)}", f"{cm} @data-structure-type: {s['type']}", f"{cm} @complexities:"]
    lines += [f"{cm}   {op}: {cost[op]}" for op in ops] + [f"{cm}   build: {s['build']}"]
    if s.get("cnote"):
        lines.append(f"{cm}   note: {s['cnote']}")
    lines += [f"{cm} @memory:", f"{cm}   layout: {s['layout']}", f"{cm}   node: {s['node'](names)}",
              f"{cm}   tags: {s['tags']}", f"{cm}   other: {s['other'](names) if callable(s['other']) else s['other']}", f"{cm}   note: {s['note']}"]
    return "\n".join(lines) + "\n", ops


def main():
    written = []
    for key, s in STRUCTS.items():
        for variant in SIDES:
            hpy, ops = header("#", key, variant)
            hcpp, _ = header("//", key, variant)
            folder = "-".join(o for o in ops if o not in FREE_OPS) + ("" if key == "tree" else "__" + s["type"])
            path = os.path.join(DIR, folder)
            os.makedirs(path, exist_ok=True)
            py = s["py"].replace("# __SIGN_DOC__", "\n".join("# " + l for l in SIGN_DOC.split("\n")))
            py = py.replace("__SIDES__", SIDES_PY).replace("__QUERIES__", QUERIES_PY.replace("__Q__", s["q"]))
            imports = "from math import isqrt\n\n\n" if key == "sqrt" else "\n"
            write_template(os.path.join(path, "template.py"), "\n" + hpy + imports + pick(py, variant).lstrip("\n"))
            cpp = s["cpp"].replace("// __SIGN_DOC__", "\n".join("// " + l for l in SIGN_DOC.split("\n")))
            cpp = cpp.replace("__SIDES__", SIDES_CPP).replace("__QUERIES__", QUERIES_CPP.replace("__Q__", s["q"]))
            write_template(os.path.join(path, "template.cpp"), PRELUDE + hcpp + pick(cpp, variant))
            written.append(folder)
    print("\n".join(written))


if __name__ == "__main__":
    main()
