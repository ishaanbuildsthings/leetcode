// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSum-maxPrefixSumStartingAtIdx0-maxSuffixSum-maxSuffixSumEndingAtLastIdx-minPrefixSum-minPrefixSumStartingAtIdx0-minSuffixSum-minSuffixSumEndingAtLastIdx-pointGet-rangeAdd-rangeSum__kinetic-seg-tree/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: addAll getAll maxPrefixSum maxPrefixSumStartingAtIdx0 maxSuffixSum maxSuffixSumEndingAtLastIdx minPrefixSum minPrefixSumStartingAtIdx0 minSuffixSum minSuffixSumEndingAtLastIdx pointGet rangeAdd rangeSum sumAll
// @data-structure-type: kinetic-seg-tree
// @complexities:
//   addAll: log^2(N) amortized †
//   getAll: N
//   maxPrefixSum: log(N)
//   maxPrefixSumStartingAtIdx0: 1
//   maxSuffixSum: log(N)
//   maxSuffixSumEndingAtLastIdx: 1
//   minPrefixSum: log(N)
//   minPrefixSumStartingAtIdx0: 1
//   minSuffixSum: log(N)
//   minSuffixSumEndingAtLastIdx: 1
//   pointGet: log(N)
//   rangeAdd: log^2(N) amortized †
//   rangeSum: log(N)
//   sumAll: 1
//   build: N
//   note: † only while your adds keep one sign (all >= 0, or all <= 0; the tree starts set up for >= 0); each switch of sign rebuilds the whole tree, O(N), so signs that switch often make every add O(N) (use the hull bridge template then). The log^2(N) amortized bound is proven: a range add tilts the prefix sums with slopes rising left to right, so a node's winner only moves one way under adds that cover it, and an add on part of the array can undo that only in the O(log N) nodes it cuts. With only addAll it is O(N log N) in total over the whole run
// @memory:
//   layout: 4n-recursive
//   node: mxI[4*N] mxV[4*N] mxM[4*N] mnI[4*N] mnV[4*N] mnM[4*N]
//   tags: heat[4*N] add[4*N]
//   other: none
//   note: per node and per side: the winner's index, its prefix sum now, and its melt (the heat left before a winner below changes); tags: pending heat and constant; the whole sum is kept apart

// Best prefix / suffix sum of any range: max / min over l <= i <= r of a[l] + ... + a[i] or of a[i] + ... + a[r], with
// rangeAdd(l, r, v) and addAll(v).
// Speed depends on the SIGNS of your adds (any sign is allowed and always correct):
//   - adds that keep one sign (all >= 0, or all <= 0; 0 is free): O(log^2 N) amortized each
//   - each switch of sign (an add < 0 after adds > 0, or the other way): one extra O(N) rebuild
//   - signs that switch often (worst: alternating): O(N) per add, so use the hull bridge template instead
// The tree starts set up for adds >= 0, so a first add < 0 counts as a switch.
// Why: an add of v to a[l..r] adds v * (i - l + 1) to each prefix sum P[i] on l..r and v * (r - l + 1) after r. The
// best prefix sum of a[l..r] is max(P[l..r]) - P[l - 1]; the min suffix sum is P[r] - max(P[l - 1..r - 1]) and the max
// one P[r] - min(P[l - 1..r - 1]) (P[-1] = 0), so max prefix and min suffix sums use the max side, min prefix and max
// suffix sums the min side. Treat P[i] as a line with slope i + 1: an add raises the lines on l..r by v times their
// slope ("heat") plus a constant. Each node keeps its winner (the index of its max / min P now) and melt = how much
// more heat it takes before some winner below it changes; heat below a node's melt is just a lazy tag. Two lines cross
// once, so while the heat only grows (one sign) each pair swaps at most once, which bounds the work; for adds of the
// other sign the tree is rebuilt with slopes -(i + 1). The tree holds P[0..n-2] and tot = P[n - 1] (the whole sum) is
// kept apart, so the whole-array queries read only the root and tot. T: int, long long, ...; every sum is kept in S
// (long long for small T); crossing points use __int128.
template <typename T>
struct KineticPrefixSumTree {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    static constexpr S INF = numeric_limits<S>::max();  // a leaf's melt: no heat changes a single line's winner
    int n, m, sgn;  // the tree holds P[0..m-1], m = n - 1
    S tot = 0;  // P[n - 1], the whole sum
    vector<S> heat, add;  // pending heat for the children (each line rises by heat * its slope) and pending constant
    vector<int> mxI;
    vector<S> mxV, mxM;  // max: winner index, its P now, melt
    vector<int> mnI;
    vector<S> mnV, mnM;  // the same for the min

    // O(N)
    explicit KineticPrefixSumTree(const vector<T>& a) : n((int)a.size()), m(n - 1) {
        vector<S> P(n);
        S s = 0;
        for (int i = 0; i < n; i++) P[i] = s += a[i];
        tot = s;
        reset(P, 1);
    }

    // build over the prefix sums P[0..m-1], for adds of sign sg (slopes sg * (i + 1))
    void reset(const vector<S>& P, int sg) {
        sgn = sg;
        heat.assign(4 * m, 0), add.assign(4 * m, 0);
        mxI.assign(4 * m, 0), mxV.assign(4 * m, 0), mxM.assign(4 * m, 0);
        mnI.assign(4 * m, 0), mnV.assign(4 * m, 0), mnM.assign(4 * m, 0);
        if (m) build(1, 0, m - 1, P);
    }

    void build(int x, int tl, int tr, const vector<S>& P) {
        if (tl == tr) {
            mxI[x] = tl, mxV[x] = P[tl], mxM[x] = INF;
            mnI[x] = tl, mnV[x] = P[tl], mnM[x] = INF;
            return;
        }
        int tm = (tl + tr) / 2;
        build(2 * x, tl, tm, P);
        build(2 * x + 1, tm + 1, tr, P);
        pull(x);
    }

    S slope(int i) const { return S(sgn) * (i + 1); }

    // every line under x rises by h * slope + c
    void apply(int x, S h, S c) {
        mxV[x] += slope(mxI[x]) * h + c;
        if (mxM[x] != INF) mxM[x] -= h;
        mnV[x] += slope(mnI[x]) * h + c;
        if (mnM[x] != INF) mnM[x] -= h;
        heat[x] += h, add[x] += c;
    }

    void push(int x) {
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
        {  // max: the larger P wins, on a tie the steeper line (it stays ahead as heat grows)
            bool left = mxV[L] > mxV[R] || (mxV[L] == mxV[R] && slope(mxI[L]) >= slope(mxI[R]));
            int w = left ? L : R, o = left ? R : L;
            mxI[x] = mxI[w], mxV[x] = mxV[w];
            mxM[x] = min(mxM[L], mxM[R]);
            S kw = slope(mxI[w]), ko = slope(mxI[o]);
            if (ko > kw) mxM[x] = min(mxM[x], catchUp((__int128)mxV[w] - mxV[o], ko - kw));
        }
        {  // min: the smaller P wins, on a tie the flatter line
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
        push(x);  // (a leaf never gets here: its melt is infinite)
        int tm = (tl + tr) / 2;
        heatUp(2 * x, tl, tm, l, r, h, c);
        heatUp(2 * x + 1, tm + 1, tr, l, r, h, c);
        pull(x);
    }

    // max (sign 1) / min (sign -1) of P[i] now over l..r, V = mxV / mnV
    S query(int x, int tl, int tr, int l, int r, const vector<S>& V, int sign) {
        if (l <= tl && tr <= r) return V[x];
        push(x);
        int tm = (tl + tr) / 2;
        if (r <= tm) return query(2 * x, tl, tm, l, r, V, sign);
        if (l > tm) return query(2 * x + 1, tm + 1, tr, l, r, V, sign);
        S a = query(2 * x, tl, tm, l, r, V, sign), b = query(2 * x + 1, tm + 1, tr, l, r, V, sign);
        return (sign > 0 ? a >= b : a <= b) ? a : b;
    }

    // P[i] now (P[-1] = 0)
    S at(int i) {
        if (i < 0) return 0;
        if (i == m) return tot;
        return query(1, 0, m - 1, i, i, mxV, 1);
    }

    // max (sign 1) / min (sign -1) of P[i] now over from <= i <= to, for -1 <= from <= to <= n - 1; V = mxV / mnV
    S best(int from, int to, const vector<S>& V, int sign) {
        S res = 0;
        bool any = false;
        auto take = [&](S v) {
            if (!any || (sign > 0 ? v > res : v < res)) res = v, any = true;
        };
        if (from < 0) take(0), from = 0;  // P[-1] = 0
        if (to == m) take(tot), to--;  // P[n - 1] = tot
        if (from <= to) take(query(1, 0, m - 1, from, to, V, sign));
        return res;
    }

    // P[0..m-1] now (pushes every tag down)
    void prefixes(int x, int tl, int tr, vector<S>& out) {
        if (tl == tr) {
            out.push_back(mxV[x]);
            return;
        }
        push(x);
        int tm = (tl + tr) / 2;
        prefixes(2 * x, tl, tm, out);
        prefixes(2 * x + 1, tm + 1, tr, out);
    }

    void addRange(int l, int r, S v) {
        if (v == 0) return;
        tot += v * (r - l + 1);
        if (l >= m) return;  // (only P[n - 1] moves)
        if ((v > 0) != (sgn > 0)) {  // the other sign: rebuild with flipped slopes, O(N)
            vector<S> P;
            prefixes(1, 0, m - 1, P);
            reset(P, -sgn);
        }
        heatUp(1, 0, m - 1, l, min(r, m - 1), v > 0 ? v : -v, -v * l);  // P[i] += v * (i - l + 1) on l..r
        if (r + 1 < m) heatUp(1, 0, m - 1, r + 1, m - 1, 0, v * (r - l + 1));  // and v * (r - l + 1) after r
    }

    // O(log^2 N) amortized -- a[i] += v for l <= i <= r, while your adds keep one sign; a switch of sign rebuilds,
    // O(N); needs 0 <= l <= r < n, else throws out_of_range
    void rangeAdd(int l, int r, T v) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAdd: needs 0 <= l <= r < n");
        addRange(l, r, S(v));
    }

    // O(log^2 N) amortized -- a[i] += v for every i, while your adds keep one sign; a switch of sign rebuilds, O(N)
    void addAll(T v) { addRange(0, n - 1, S(v)); }

    // O(logN) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(int i) {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return T(at(i) - at(i - 1));
    }

    // O(logN) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeSum: needs 0 <= l <= r < n");
        return at(r) - at(l - 1);
    }

    // O(1) -- a[0] + ... + a[n - 1]
    S sumAll() const { return tot; }

    // O(logN) -- max over l <= i <= r of a[l] + ... + a[i]; needs 0 <= l <= r < n, else throws out_of_range
    S maxPrefixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxPrefixSum: needs 0 <= l <= r < n");
        return best(l, r, mxV, 1) - at(l - 1);
    }

    // O(1) -- max over i of a[0] + ... + a[i] (a non-empty prefix)
    S maxPrefixSumStartingAtIdx0() { return best(0, n - 1, mxV, 1); }

    // O(logN) -- min over l <= i <= r of a[i] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range
    S minSuffixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("minSuffixSum: needs 0 <= l <= r < n");
        return at(r) - best(l - 1, r - 1, mxV, 1);
    }

    // O(1) -- min over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    S minSuffixSumEndingAtLastIdx() { return tot - best(-1, n - 2, mxV, 1); }

    // O(logN) -- min over l <= i <= r of a[l] + ... + a[i]; needs 0 <= l <= r < n, else throws out_of_range
    S minPrefixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("minPrefixSum: needs 0 <= l <= r < n");
        return best(l, r, mnV, -1) - at(l - 1);
    }

    // O(1) -- min over i of a[0] + ... + a[i] (a non-empty prefix)
    S minPrefixSumStartingAtIdx0() { return best(0, n - 1, mnV, -1); }

    // O(logN) -- max over l <= i <= r of a[i] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range
    S maxSuffixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxSuffixSum: needs 0 <= l <= r < n");
        return at(r) - best(l - 1, r - 1, mnV, -1);
    }

    // O(1) -- max over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    S maxSuffixSumEndingAtLastIdx() { return tot - best(-1, n - 2, mnV, -1); }

    // O(N) -- the whole array as it is now
    vector<T> getAll() {
        vector<S> P;
        if (m) prefixes(1, 0, m - 1, P);
        P.push_back(tot);
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = T(P[i] - (i ? P[i - 1] : S(0)));
        return out;
    }
};
