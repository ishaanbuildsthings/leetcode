// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/maxPrefixSum-maxSubarraySum-maxSuffixSum-minPrefixSum-minSubarraySum-minSuffixSum-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeChmin-rangeMax-rangeSum/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: getAll maxAll maxPrefixSum maxSubarraySum maxSuffixSum minPrefixSum minSubarraySum minSuffixSum pointAdd pointAssign pointChmax pointChmin pointGet rangeChmin rangeMax rangeSum sumAll
// @data-structure-type: beats
// @complexities:
//   getAll: N
//   maxAll: 1
//   maxPrefixSum: log(N)
//   maxSubarraySum: log(N)
//   maxSuffixSum: log(N)
//   minPrefixSum: log(N)
//   minSubarraySum: log(N)
//   minSuffixSum: log(N)
//   pointAdd: log^3(N) amortized
//   pointAssign: log^3(N) amortized
//   pointChmax: log^3(N) amortized
//   pointChmin: log^3(N) amortized
//   pointGet: log(N)
//   rangeChmin: log^3(N) amortized
//   rangeMax: log(N)
//   rangeSum: log(N)
//   sumAll: 1
//   build: N
//   note: log^3(N) amortized is the bound cited for this beats + kinetic tree (Luogu P6792, SNOI2020): beats pays for the nodes a chmax walks past with the drop in distinct values, and the kinetic part pays for the overtakes, which never undo since raises only grow; in practice it runs near log^2(N). A point update does O(log N) work itself; its amortized cost counts what it can set up for later chmaxes
// @memory:
//   layout: 4n-recursive
//   node: e[4*N] e2[4*N] cnt[4*N] sm[4*N] melt[4*N] maxPreV[4*N] maxPreK[4*N] maxSufV[4*N] maxSufK[4*N] maxBestV[4*N] maxBestK[4*N] minPreV[4*N] minPreK[4*N] minSufV[4*N] minSufK[4*N] minBestV[4*N] minBestK[4*N]
//   tags: none
//   other: none
//   note: per node: b's minimum, second minimum and their count (a pending raise is read off a child's minimum being below its parent's), the sum, the melt, and per side the best prefix / suffix / subarray sums with how many minimums each holds

// Best subarray / prefix / suffix sum of any range with rangeChmin(l, r, x) (a[i] = min(a[i], x)) and point updates.
// Why: segment tree beats plus kinetic timers. The tree works on b = D * a (D = -1: b = -a, so rangeChmin on a raises
// the small values of b). Each node keeps b's minimum e, second minimum e2 and how many elements equal e; a chmax
// with e < x < e2 on a whole node just raises those minimums by d = x - e (beats; otherwise it goes down). Raising them
// by d raises each sum of a by D * d times how many of them it holds, so the node keeps its total and its best prefix,
// suffix and subarray sums as lines (value, count of minimums) and its melt: the raise it can take before some best
// below it is overtaken by one holding more minimums. A raise below the melt stays at the node; otherwise the tree goes
// down and re-picks. Raises only grow, so a winner never comes back, which bounds the work. The min side keeps every
// sum negated, so it takes maxes too. T: int, long long, ...; sums are kept in S (long long for small T); crossing
// points use __int128.
template <typename T>
struct ChminSubarraySums {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    static constexpr S INF = numeric_limits<S>::max();  // a leaf's second minimum and melt
    static constexpr int D = -1;  // b = D * a: rangeChmin on a is a chmax on b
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
    explicit ChminSubarraySums(const vector<T>& a) : n((int)a.size()) {
        int SZ = 4 * n;
        e.assign(SZ, 0), e2.assign(SZ, INF), sm.assign(SZ, 0), melt.assign(SZ, INF), cnt.assign(SZ, 0);
        for (int sg : {1, -1}) sides.push_back(Side(sg, SZ));  // the max side, then the min side (kept negated)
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
        for (Side& sd : sides) sd.preV[x] = sd.sufV[x] = sd.bestV[x] = sd.sg * v,
            sd.preK[x] = sd.sufK[x] = sd.bestK[x] = 1;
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
            m = min(m,
                win(v, k, sd.sufV[L] + sd.preV[R], sd.sufK[L] * mL + sd.preK[R] * mR, c, sd.bestV[x], sd.bestK[x]));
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

    // O(log^3 N) amortized -- a[i] = min(a[i], x) for l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    void rangeChmin(int l, int r, T x) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeChmin: needs 0 <= l <= r < n");
        chmax(1, 0, n - 1, l, r, D * S(x));
    }

    // O(log^3 N) amortized -- a[i] += v; needs 0 <= i < n, else throws out_of_range
    void pointAdd(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointAdd: needs 0 <= i < n");
        set(1, 0, n - 1, i, S(pointGet(i)) + v);
    }

    // O(log^3 N) amortized -- a[i] = v; needs 0 <= i < n, else throws out_of_range
    void pointAssign(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointAssign: needs 0 <= i < n");
        set(1, 0, n - 1, i, v);
    }

    // O(log^3 N) amortized -- a[i] = max(a[i], v); needs 0 <= i < n, else throws out_of_range
    void pointChmax(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointChmax: needs 0 <= i < n");
        if (v > pointGet(i)) set(1, 0, n - 1, i, v);
    }

    // O(log^3 N) amortized -- a[i] = min(a[i], v); needs 0 <= i < n, else throws out_of_range
    void pointChmin(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointChmin: needs 0 <= i < n");
        if (v < pointGet(i)) set(1, 0, n - 1, i, v);
    }

    // O(logN) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(int i) {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return T(agg(sides.front(), 1, 0, n - 1, i, i).sum);
    }

    // O(logN) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeSum: needs 0 <= l <= r < n");
        return agg(sides.front(), 1, 0, n - 1, l, r).sum;
    }

    // O(1) -- a[0] + ... + a[n - 1]
    S sumAll() const { return sm[1]; }

    // O(logN) -- max of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeMax(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMax: needs 0 <= l <= r < n");
        return D * low(1, 0, n - 1, l, r);
    }

    // O(1) -- max of the whole array
    S maxAll() const { return D * e[1]; }

    // O(logN) -- max sum of a non-empty subarray of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S maxSubarraySum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxSubarraySum: needs 0 <= l <= r < n");
        return query(sides.front(), l, r, 3);
    }

    // O(logN) -- max of a[l] + ... + a[i] over l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    S maxPrefixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxPrefixSum: needs 0 <= l <= r < n");
        return query(sides.front(), l, r, 1);
    }

    // O(logN) -- max of a[i] + ... + a[r] over l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    S maxSuffixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxSuffixSum: needs 0 <= l <= r < n");
        return query(sides.front(), l, r, 2);
    }

    // O(logN) -- min sum of a non-empty subarray of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S minSubarraySum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("minSubarraySum: needs 0 <= l <= r < n");
        return -query(sides.back(), l, r, 3);
    }

    // O(logN) -- min of a[l] + ... + a[i] over l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    S minPrefixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("minPrefixSum: needs 0 <= l <= r < n");
        return -query(sides.back(), l, r, 1);
    }

    // O(logN) -- min of a[i] + ... + a[r] over l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    S minSuffixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("minSuffixSum: needs 0 <= l <= r < n");
        return -query(sides.back(), l, r, 2);
    }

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
