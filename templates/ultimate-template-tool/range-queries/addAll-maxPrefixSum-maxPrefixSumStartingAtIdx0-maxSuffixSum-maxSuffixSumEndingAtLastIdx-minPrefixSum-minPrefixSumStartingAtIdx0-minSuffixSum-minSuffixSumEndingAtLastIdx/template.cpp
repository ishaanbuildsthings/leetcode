// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSum-maxPrefixSumStartingAtIdx0-maxSuffixSum-maxSuffixSumEndingAtLastIdx-minPrefixSum-minPrefixSumStartingAtIdx0-minSuffixSum-minSuffixSumEndingAtLastIdx/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: addAll getAll maxPrefixSum maxPrefixSumStartingAtIdx0 maxSuffixSum maxSuffixSumEndingAtLastIdx minPrefixSum minPrefixSumStartingAtIdx0 minSuffixSum minSuffixSumEndingAtLastIdx
// @data-structure-type: hull-tree
// @complexities:
//   addAll: 1
//   getAll: N
//   maxPrefixSum: log^2(N)
//   maxPrefixSumStartingAtIdx0: log(N)
//   maxSuffixSum: log^2(N)
//   maxSuffixSumEndingAtLastIdx: log(N)
//   minPrefixSum: log^2(N)
//   minPrefixSumStartingAtIdx0: log(N)
//   minSuffixSum: log^2(N)
//   minSuffixSumEndingAtLastIdx: log(N)
//   build: N*log(N)
// @memory:
//   layout: pow2-iterative
//   node: up[1*N*log(N)] lo[1*N*log(N)]
//   tags: none
//   other: P[1*N] upSt[4*N] loSt[4*N]
//   note: each node keeps the hull of its own points (i + 1, P[i]), so every level holds at most N points; all hulls sit in one array, node x's from upSt[x] to upSt[x + 1]

// Best prefix / suffix sum of any range: max / min over l <= i <= r of a[l] + ... + a[i] or of a[i] + ... + a[r], with
// addAll(v) (a[i] += v for every i).
// Why it works: adding v to every a[i] adds v * (i + 1) to the prefix sum P[i]. With added = the total of every addAll
// so far, P[i] = P0[i] + added * (i + 1), where P0 is the prefix sums you built with. The best prefix sum of a[l..r] is
// max(P[l..r]) - P[l - 1]; the min suffix sum is P[r] - max(P[l - 1..r - 1]) and the max one P[r] - min(P[l - 1..r -
// 1])
// (P[-1] = 0), so max prefix and min suffix sums use the max side, min prefix and max suffix sums the min side. The
// points (i + 1, P0[i]) never move: each node of a pow2 seg tree keeps the hull of its own points (upper for max, lower
// for min), and a query asks the O(log N) nodes covering the range for their best point in the direction (added, 1), by
// binary search on each hull. The tree holds P[0..n-2] and P[n - 1] (the whole sum) is kept apart, so the whole-array
// queries read only the root's hull. All hulls sit in one array (node x's are pts[st[x] .. st[x + 1])). Adds may have
// any sign, in any order. T: int, long long, ...; every sum is kept in S (long long for small T); hull tests use
// __int128. For adds to a range, see the kinetic or sqrt prefix sum templates.
template <typename T>
struct PrefixSumHullTree {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    int n, size;
    S added = 0;  // the total of every addAll so far
    vector<S> P;  // P[i] = a[0] + ... + a[i], as built (before any add)
    vector<int> up, upSt;  // upper hulls, left to right: node x's are up[upSt[x] .. upSt[x + 1])
    vector<int> lo, loSt;  // the same for the lower hulls

    // O(NlogN)
    explicit PrefixSumHullTree(const vector<T>& a) : n((int)a.size()), size(1), P(a.size()) {
        S s = 0;
        for (int i = 0; i < n; i++) P[i] = s += a[i];
        while (size < n - 1) size *= 2;  // (the tree holds P[0..n-2])
        build(1, up, upSt);
        build(-1, lo, loSt);
    }

    // every node's hull, built from its children's (stored root first, so node x's points end where x + 1's start)
    void build(int sign, vector<int>& pts, vector<int>& st) {
        vector<vector<int>> h(2 * size);
        for (int i = 0; i < n - 1; i++) h[size + i] = {i};
        for (int x = size - 1; x > 0; x--) {
            vector<int>& out = h[x];
            for (int c : {2 * x, 2 * x + 1}) {  // (the left child's points all come first)
                for (int i : h[c]) {
                    // drop the last point unless it's strictly above (upper) / below (lower) the line from the one
                    // before to i
                    while (out.size() >= 2) {
                        int p = out[out.size() - 2], q = out.back();
                        __int128 cr = (__int128)(q - p) * (P[i] - P[p]) - (__int128)(P[q] - P[p]) * (i - p);
                        if (sign > 0 ? cr >= 0 : cr <= 0) out.pop_back();
                        else break;
                    }
                    out.push_back(i);
                }
            }
        }
        st.assign(2 * size + 1, 0);
        for (int x = 1; x < 2 * size; x++) st[x + 1] = st[x] + (int)h[x].size();
        pts.resize(st[2 * size]);
        for (int x = 1; x < 2 * size; x++) copy(h[x].begin(), h[x].end(), pts.begin() + st[x]);
    }

    S at(int i) const { return i < 0 ? S(0) : P[i] + added * (i + 1); }  // P[i] now (P[-1] = 0)

    // the better of res and the best P[i] now on node x's hull (max: sign 1, min: sign -1)
    S best(const vector<int>& pts, const vector<int>& st, int x, int sign, S res) const {
        int lo_ = st[x], hi_ = st[x + 1] - 1;
        if (lo_ > hi_) return res;
        while (lo_ < hi_) {  // along the hull the value gets better, then stops: find where
            int m = (lo_ + hi_) / 2, i = pts[m], j = pts[m + 1];
            S gain = P[j] - P[i] + added * (j - i);
            if (sign > 0 ? gain > 0 : gain < 0) lo_ = m + 1;
            else hi_ = m;
        }
        S v = at(pts[lo_]);
        return (sign > 0 ? v > res : v < res) ? v : res;
    }

    // max / min of P[i] now over from <= i <= to, for -1 <= from <= to <= n - 1
    S rangeBest(const vector<int>& pts, const vector<int>& st, int from, int to, int sign) const {
        S res = at(to);  // (P[n - 1] isn't in the tree)
        if (from < 0) {  // P[-1] = 0
            res = sign > 0 ? max(res, S(0)) : min(res, S(0));
            from = 0;
        }
        for (int l = from + size, r = min(to, n - 2) + size + 1; l < r; l >>= 1, r >>= 1) {
            if (l & 1) res = best(pts, st, l++, sign, res);
            if (r & 1) res = best(pts, st, --r, sign, res);
        }
        return res;
    }

    // O(1) -- a[i] += v for every i (any sign)
    void addAll(T v) { added += v; }

    // O(log^2 N) -- max over l <= i <= r of a[l] + ... + a[i]; needs 0 <= l <= r < n, else throws out_of_range
    S maxPrefixSum(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxPrefixSum: needs 0 <= l <= r < n");
        return rangeBest(up, upSt, l, r, 1) - at(l - 1);
    }

    // O(logN) -- max over i of a[0] + ... + a[i] (a non-empty prefix)
    S maxPrefixSumStartingAtIdx0() const { return best(up, upSt, 1, 1, at(n - 1)); }

    // O(log^2 N) -- min over l <= i <= r of a[i] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range
    S minSuffixSum(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("minSuffixSum: needs 0 <= l <= r < n");
        return at(r) - rangeBest(up, upSt, l - 1, r - 1, 1);
    }

    // O(logN) -- min over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    S minSuffixSumEndingAtLastIdx() const { return at(n - 1) - best(up, upSt, 1, 1, S(0)); }

    // O(log^2 N) -- min over l <= i <= r of a[l] + ... + a[i]; needs 0 <= l <= r < n, else throws out_of_range
    S minPrefixSum(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("minPrefixSum: needs 0 <= l <= r < n");
        return rangeBest(lo, loSt, l, r, -1) - at(l - 1);
    }

    // O(logN) -- min over i of a[0] + ... + a[i] (a non-empty prefix)
    S minPrefixSumStartingAtIdx0() const { return best(lo, loSt, 1, -1, at(n - 1)); }

    // O(log^2 N) -- max over l <= i <= r of a[i] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range
    S maxSuffixSum(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxSuffixSum: needs 0 <= l <= r < n");
        return at(r) - rangeBest(lo, loSt, l - 1, r - 1, -1);
    }

    // O(logN) -- max over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    S maxSuffixSumEndingAtLastIdx() const { return at(n - 1) - best(lo, loSt, 1, -1, S(0)); }

    // O(N) -- the whole array as it is now
    vector<T> getAll() const {
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = T(P[i] - (i ? P[i - 1] : S(0)) + added);
        return out;
    }
};
