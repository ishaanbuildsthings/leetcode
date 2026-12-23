// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSum-maxSubarraySum-maxSuffixSum-minPrefixSum-minSubarraySum-minSuffixSum-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeSum__kinetic-seg-tree/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: addAll getAll maxPrefixSum maxSubarraySum maxSuffixSum minPrefixSum minSubarraySum minSuffixSum pointAdd pointAssign pointChmax pointChmin pointGet rangeAdd rangeSum sumAll
// @data-structure-type: kinetic-seg-tree
// @complexities:
//   addAll: log^3(N) amortized †
//   getAll: N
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
//   rangeAdd: log^3(N) amortized †
//   rangeSum: log(N)
//   sumAll: 1
//   build: N
//   note: † only while your adds keep one sign (all >= 0, or all <= 0; the tree starts set up for >= 0; point updates don't count); each switch of sign rebuilds the whole tree, O(N), so signs that switch often make every add O(N) (use the sqrt template then). log^3(N) amortized is the proven bound for kinetic trees of best subarray sums (a longer sum only gains on a shorter one, but the best prefix, suffix and subarray of a node can trade places in more ways than a single max can); in practice it runs near log^2(N). A point update does O(log N) work itself; its amortized cost counts the overtakes it can set up for later adds
// @memory:
//   layout: 4n-recursive
//   node: sm[4*N] melt[4*N] maxPreV[4*N] maxPreK[4*N] maxSufV[4*N] maxSufK[4*N] maxBestV[4*N] maxBestK[4*N] minPreV[4*N] minPreK[4*N] minSufV[4*N] minSufK[4*N] minBestV[4*N] minBestK[4*N]
//   tags: heat[4*N]
//   other: none
//   note: per node: its total, its melt (the heat left before some best below it is overtaken), and per side its best prefix / suffix / subarray sums with their lengths; tags: pending heat

// Best subarray / prefix / suffix sum of any range with rangeAdd, addAll and point updates, with fast queries.
// Speed depends on the SIGNS of your adds (any sign is allowed and always correct):
//   - adds that keep one sign (all >= 0, or all <= 0; 0 is free): O(log^3 N) amortized each (in practice near log^2 N)
//   - each switch of sign (an add < 0 after adds > 0, or the other way): one extra O(N) rebuild
//   - signs that switch often (worst: alternating): O(N) per add, so use the sqrt template instead
// The tree starts set up for adds >= 0, so a first add < 0 counts as a switch. Point updates don't count toward the
// sign.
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
        for (int sg : {1, -1}) sides.push_back(Side(sg, SZ));  // the max side, then the min side (kept negated)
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
        for (Side& sd : sides) sd.preV[x] = sd.sufV[x] = sd.bestV[x] = sd.sg * v,
            sd.preK[x] = sd.sufK[x] = sd.bestK[x] = 1;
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
            m = min(m,
                win(sd.preV[L], sd.preK[L], sd.sg * sm[L] + sd.preV[R], tm - tl + 1 + sd.preK[R], c, sd.preV[x],
                sd.preK[x]));
            // best suffix: one inside R, or a suffix of L then all of R
            m = min(m,
                win(sd.sufV[R], sd.sufK[R], sd.sg * sm[R] + sd.sufV[L], tr - tm + sd.sufK[L], c, sd.sufV[x],
                sd.sufK[x]));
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

    // O(log^3 N) amortized -- a[i] += v for l <= i <= r, while your adds keep one sign; a switch of sign rebuilds,
    // O(N); needs 0 <= l <= r < n, else throws out_of_range
    void rangeAdd(int l, int r, T v) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAdd: needs 0 <= l <= r < n");
        addRange(l, r, v);
    }

    // O(log^3 N) amortized -- a[i] += v for every i, while your adds keep one sign; a switch of sign rebuilds, O(N)
    void addAll(T v) { addRange(0, n - 1, v); }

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
