// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-addArithSeqAll-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeAddArithSeq-rangeAssign-rangeMax-rangeMin__kinetic-seg-tree/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: addAll addArithSeqAll getAll maxAll minAll pointAdd pointAssign pointChmax pointChmin pointGet rangeAdd rangeAddArithSeq rangeAssign rangeMax rangeMin
// @data-structure-type: kinetic-seg-tree
// @complexities:
//   addAll: 1
//   addArithSeqAll: log^2(N) amortized †
//   getAll: N
//   maxAll: 1
//   minAll: 1
//   pointAdd: log^2(N) amortized
//   pointAssign: log^2(N) amortized
//   pointChmax: log^2(N) amortized
//   pointChmin: log^2(N) amortized
//   pointGet: log(N)
//   rangeAdd: log^2(N) amortized
//   rangeAddArithSeq: log^2(N) amortized †
//   rangeAssign: log^2(N) amortized
//   rangeMax: log(N)
//   rangeMin: log(N)
//   build: N
//   note: † only while your rangeAddArithSeq / addArithSeqAll steps keep one sign (all >= 0, or all <= 0; the tree starts set up for >= 0); each switch of the step's sign rebuilds the whole tree, O(N), so steps whose sign switches often make every add O(N) (use the hull bridge template then). The log^2(N) amortized bounds are proven: with slopes rising left to right, a node's winner only moves one way under adds that cover it, and an update on part of the array can undo that only in the O(log N) nodes it cuts. An add over the whole array costs O(1) plus those moves, O(N log N) in total over the whole run
// @memory:
//   layout: 4n-recursive
//   node: mxI[4*N] mxV[4*N] mxM[4*N] mnI[4*N] mnV[4*N] mnM[4*N]
//   tags: heat[4*N] add[4*N] asg[4*N] asv[4*N]
//   other: none
//   note: per node and per side: the winner's index, its value now, and its melt (the heat left before a winner below changes); tags: pending heat and constant, and a pending rangeAssign before them

// Range max / min with rangeAddArithSeq(l, r, start, step) (a[l] += start, a[l + 1] += start + step, ...), rangeAdd,
// addAll, addArithSeqAll, rangeAssign and point updates, with fast queries.
// Speed depends on the SIGNS of your rangeAddArithSeq steps (any sign is allowed and always correct):
//   - steps that keep one sign (all >= 0, or all <= 0; a step of 0 is a plain add): O(log^2 N) amortized each
//   - each switch of the step's sign: one extra O(N) rebuild
//   - steps whose sign switches often (worst: alternating): O(N) per add, so use the hull bridge template instead
// The tree starts set up for steps >= 0, so a first step < 0 counts as a switch.
// Why: treat a[i] as a line with slope i: a progression add raises the lines on l..r by step times their slope ("heat")
// plus a constant. Each node keeps its winner (the index of its max / min) and melt = how much more heat it takes
// before some winner below it changes; heat below a node's melt, and any constant, is just a lazy tag. Two lines cross
// once, so while the heat only grows (one sign) each pair swaps at most once, which bounds the work; for steps of the
// other sign the tree is rebuilt with slopes -i.
// rangeAssign makes a whole node equal: its winner is then the steepest line (max) or the flattest
// (min), which no heat ever changes.
// T: int, long long, ...; values are kept in S (long long for small T); crossing points use __int128.
template <typename T>
struct KineticArithSeqTree {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    static constexpr S INF = numeric_limits<S>::max();  // a leaf's melt: no heat changes a single line's winner
    int n, sgn;
    vector<S> heat, add;  // pending heat for the children (each line rises by heat * its slope) and pending constant
    vector<int> mxI;
    vector<S> mxV, mxM;  // max: winner index, its value, melt
    vector<int> mnI;
    vector<S> mnV, mnM;  // the same for the min
    vector<char> asg;  // a pending rangeAssign for the children (before the heat and constant) ...
    vector<S> asv;  // ... and its value

    // O(N)
    explicit KineticArithSeqTree(const vector<T>& a) : n((int)a.size()) { reset(vector<S>(a.begin(), a.end()), 1); }

    // build over vals, for steps of sign sg (slopes sg * i)
    void reset(const vector<S>& vals, int sg) {
        sgn = sg;
        heat.assign(4 * n, 0), add.assign(4 * n, 0);
        mxI.assign(4 * n, 0), mxV.assign(4 * n, 0), mxM.assign(4 * n, 0);
        mnI.assign(4 * n, 0), mnV.assign(4 * n, 0), mnM.assign(4 * n, 0);
        asg.assign(4 * n, 0), asv.assign(4 * n, 0);
        build(1, 0, n - 1, vals);
    }

    void build(int x, int tl, int tr, const vector<S>& vals) {
        if (tl == tr) {
            mxI[x] = tl, mxV[x] = vals[tl], mxM[x] = INF;
            mnI[x] = tl, mnV[x] = vals[tl], mnM[x] = INF;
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
        mxV[x] += slope(mxI[x]) * h + c;
        if (mxM[x] != INF) mxM[x] -= h;
        mnV[x] += slope(mnI[x]) * h + c;
        if (mnM[x] != INF) mnM[x] -= h;
        heat[x] += h, add[x] += c;
    }

    // every value under x becomes v
    void setAll(int x, int tl, int tr, S v) {
        mxI[x] = sgn > 0 ? tr : tl, mxV[x] = v, mxM[x] = INF;  // (ties: the steeper line)
        mnI[x] = sgn > 0 ? tl : tr, mnV[x] = v, mnM[x] = INF;  // (ties: the flatter line)
        heat[x] = add[x] = 0, asg[x] = 1, asv[x] = v;
    }

    void push(int x, int tl, int tr) {
        if (asg[x]) {  // the assign came first, then the heat and constant
            int tm = (tl + tr) / 2;
            setAll(2 * x, tl, tm, asv[x]), setAll(2 * x + 1, tm + 1, tr, asv[x]), asg[x] = 0;
        }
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
        {  // max: the larger value wins, on a tie the steeper line (it stays ahead as heat grows)
            bool left = mxV[L] > mxV[R] || (mxV[L] == mxV[R] && slope(mxI[L]) >= slope(mxI[R]));
            int w = left ? L : R, o = left ? R : L;
            mxI[x] = mxI[w], mxV[x] = mxV[w];
            mxM[x] = min(mxM[L], mxM[R]);
            S kw = slope(mxI[w]), ko = slope(mxI[o]);
            if (ko > kw) mxM[x] = min(mxM[x], catchUp((__int128)mxV[w] - mxV[o], ko - kw));
        }
        {  // min: the smaller value wins, on a tie the flatter line
            bool left = mnV[L] < mnV[R] || (mnV[L] == mnV[R] && slope(mnI[L]) <= slope(mnI[R]));
            int w = left ? L : R, o = left ? R : L;
            mnI[x] = mnI[w], mnV[x] = mnV[w];
            mnM[x] = min(mnM[L], mnM[R]);
            S kw = slope(mnI[w]), ko = slope(mnI[o]);
            if (ko < kw) mnM[x] = min(mnM[x], catchUp((__int128)mnV[o] - mnV[w], kw - ko));
        }
    }

    // lines on l..r rise by h * slope + c (h >= 0)
    void heatUp(int x, int tl, int tr, int l, int r, S h, S c) {
        if (r < tl || tr < l) return;
        if (l <= tl && tr <= r && h < mxM[x] && h < mnM[x]) {  // (no winner below x changes)
            apply(x, h, c);
            return;
        }
        push(x, tl, tr);  // (a leaf never gets here: its melt is infinite)
        int tm = (tl + tr) / 2;
        heatUp(2 * x, tl, tm, l, r, h, c);
        heatUp(2 * x + 1, tm + 1, tr, l, r, h, c);
        pull(x);
    }

    // every value in l..r becomes v
    void assign(int x, int tl, int tr, int l, int r, S v) {
        if (r < tl || tr < l) return;
        if (l <= tl && tr <= r) return setAll(x, tl, tr, v);
        push(x, tl, tr);
        int tm = (tl + tr) / 2;
        assign(2 * x, tl, tm, l, r, v), assign(2 * x + 1, tm + 1, tr, l, r, v);
        pull(x);
    }

    // max (sign 1) / min (sign -1) over l..r, V = mxV / mnV
    S query(int x, int tl, int tr, int l, int r, const vector<S>& V, int sign) {
        if (l <= tl && tr <= r) return V[x];
        push(x, tl, tr);
        int tm = (tl + tr) / 2;
        if (r <= tm) return query(2 * x, tl, tm, l, r, V, sign);
        if (l > tm) return query(2 * x + 1, tm + 1, tr, l, r, V, sign);
        S a = query(2 * x, tl, tm, l, r, V, sign), b = query(2 * x + 1, tm + 1, tr, l, r, V, sign);
        return (sign > 0 ? a >= b : a <= b) ? a : b;
    }

    // every a[i] now (pushes every tag down)
    void values(int x, int tl, int tr, vector<S>& out) {
        if (tl == tr) {
            out.push_back(mxV[x]);
            return;
        }
        push(x, tl, tr);
        int tm = (tl + tr) / 2;
        values(2 * x, tl, tm, out);
        values(2 * x + 1, tm + 1, tr, out);
    }

    // O(log^2 N) amortized -- a[l] += start, a[l + 1] += start + step, ..., a[r] += start + step * (r - l), while
    // your steps keep one sign; a switch of the step's sign rebuilds, O(N); needs 0 <= l <= r < n, else throws
    // out_of_range
    void rangeAddArithSeq(int l, int r, T start, T step) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAddArithSeq: needs 0 <= l <= r < n");
        S st = step;
        if (st && (st > 0) != (sgn > 0)) {  // the other sign: rebuild with flipped slopes, O(N)
            vector<S> vals;
            values(1, 0, n - 1, vals);
            reset(vals, -sgn);
        }
        heatUp(1, 0, n - 1, l, r, st > 0 ? st : -st, S(start) - st * l);
    }

    // O(log^2 N) amortized -- a[i] += v for l <= i <= r (any sign); needs 0 <= l <= r < n, else throws out_of_range
    void rangeAdd(int l, int r, T v) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAdd: needs 0 <= l <= r < n");
        heatUp(1, 0, n - 1, l, r, 0, v);
    }

    // O(1) -- a[i] += v for every i (any sign)
    void addAll(T v) { apply(1, 0, v); }

    // O(log^2 N) amortized -- a[i] += start + step * i for every i (rangeAddArithSeq(0, n - 1, start, step): the same
    // sign rule for step)
    void addArithSeqAll(T start, T step) { rangeAddArithSeq(0, n - 1, start, step); }

    // O(log^2 N) amortized -- a[i] = v for l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    void rangeAssign(int l, int r, T v) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAssign: needs 0 <= l <= r < n");
        assign(1, 0, n - 1, l, r, v);
    }

    // O(log^2 N) amortized -- a[i] += v; needs 0 <= i < n, else throws out_of_range
    void pointAdd(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointAdd: needs 0 <= i < n");
        heatUp(1, 0, n - 1, i, i, 0, v);
    }

    // O(log^2 N) amortized -- a[i] = v; needs 0 <= i < n, else throws out_of_range
    void pointAssign(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointAssign: needs 0 <= i < n");
        heatUp(1, 0, n - 1, i, i, 0, S(v) - pointGet(i));
    }

    // O(log^2 N) amortized -- a[i] = max(a[i], v); needs 0 <= i < n, else throws out_of_range
    void pointChmax(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointChmax: needs 0 <= i < n");
        S cur = pointGet(i);
        if (v > cur) heatUp(1, 0, n - 1, i, i, 0, S(v) - cur);
    }

    // O(log^2 N) amortized -- a[i] = min(a[i], v); needs 0 <= i < n, else throws out_of_range
    void pointChmin(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointChmin: needs 0 <= i < n");
        S cur = pointGet(i);
        if (v < cur) heatUp(1, 0, n - 1, i, i, 0, S(v) - cur);
    }

    // O(logN) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(int i) {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return T(query(1, 0, n - 1, i, i, mxV, 1));
    }

    // O(logN) -- max of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeMax(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMax: needs 0 <= l <= r < n");
        return query(1, 0, n - 1, l, r, mxV, 1);
    }

    // O(1) -- max of the whole array
    S maxAll() const { return mxV[1]; }

    // O(logN) -- min of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeMin(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMin: needs 0 <= l <= r < n");
        return query(1, 0, n - 1, l, r, mnV, -1);
    }

    // O(1) -- min of the whole array
    S minAll() const { return mnV[1]; }

    // O(N) -- the whole array as it is now
    vector<T> getAll() {
        vector<S> v;
        values(1, 0, n - 1, v);
        return vector<T>(v.begin(), v.end());
    }
};
