// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSumStartingAtIdx0-maxSuffixSumEndingAtLastIdx-minPrefixSumStartingAtIdx0-minSuffixSumEndingAtLastIdx-pointGet-rangeSum/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: addAll getAll maxPrefixSumStartingAtIdx0 maxSuffixSumEndingAtLastIdx minPrefixSumStartingAtIdx0 minSuffixSumEndingAtLastIdx pointGet rangeSum sumAll
// @data-structure-type: convex-hull
// @complexities:
//   addAll: 1
//   getAll: N
//   maxPrefixSumStartingAtIdx0: log(N)
//   maxSuffixSumEndingAtLastIdx: log(N)
//   minPrefixSumStartingAtIdx0: log(N)
//   minSuffixSumEndingAtLastIdx: log(N)
//   pointGet: 1
//   rangeSum: 1
//   sumAll: 1
//   build: N
// @memory:
//   layout: none
//   node: up[1*N] lo[1*N]
//   tags: none
//   other: P[1*N]
//   note: the prefix sums as built, plus the upper / lower hull of the points (i + 1, P[i]) for i < n - 1; addAll only moves the query direction

// Best prefix / suffix sum of the whole array: max / min over i of a[0] + ... + a[i] or of a[i] + ... + a[n - 1], with
// addAll(v) (a[i] += v for every i).
// Why it works: adding v to every a[i] adds v * (i + 1) to the prefix sum P[i]. With added = the total of every addAll
// so far, P[i] = P0[i] + added * (i + 1), where P0 is the prefix sums you built with. The points (i + 1, P0[i]) never
// move, so the best P[i] is the hull point furthest in the direction (added, 1): the max is on the upper hull, the min
// on the lower hull, found by binary search. A suffix sum is a[i] + ... + a[n - 1] = P[n - 1] - P[i - 1] (P[-1] = 0),
// so the min suffix sum comes from the max prefix sums and the max suffix sum from the min ones: one hull serves both.
// The hulls hold P[0..n-2]; P[n - 1] (the whole sum) is kept apart, since prefixes need it and suffixes must skip it.
// Adds may have any sign, in any order. T: int, long long, ...; every sum is kept in S (long long for small T); hull
// tests use __int128. For max / min over a range a[l..r], or for adds to a range, see the other prefix sum templates.
template <typename T>
struct PrefixSumHull {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    int n;
    S added = 0;  // the total of every addAll so far
    vector<S> P;  // P[i] = a[0] + ... + a[i], as built (before any add)
    vector<int> up;  // indices on the upper hull of P[0..n-2], left to right
    vector<int> lo;  // indices on the lower hull of P[0..n-2], left to right

    // O(N)
    explicit PrefixSumHull(const vector<T>& a) : n((int)a.size()), P(a.size()) {
        S s = 0;
        for (int i = 0; i < n; i++) P[i] = s += a[i];
        up = hull(1);
        lo = hull(-1);
    }

    // the upper (sign 1) or lower (sign -1) hull of the points (i + 1, P[i]) for i < n - 1
    vector<int> hull(int sign) const {
        vector<int> h;
        for (int i = 0; i < n - 1; i++) {
            // drop the last point unless it's strictly above (upper) / below (lower) the line from the one before to i
            while (h.size() >= 2) {
                int a = h[h.size() - 2], b = h.back();
                __int128 cr = (__int128)(b - a) * (P[i] - P[a]) - (__int128)(P[b] - P[a]) * (i - a);
                if (sign > 0 ? cr >= 0 : cr <= 0) h.pop_back();
                else break;
            }
            h.push_back(i);
        }
        return h;
    }

    S at(int i) const { return P[i] + added * (i + 1); }  // P[i] now

    // the better of res and the best P[i] now on the hull h (max: sign 1, min: sign -1)
    S best(const vector<int>& h, int sign, S res) const {
        if (h.empty()) return res;
        int lo_ = 0, hi_ = (int)h.size() - 1;
        while (lo_ < hi_) {  // along the hull the value gets better, then stops: find where
            int m = (lo_ + hi_) / 2, i = h[m], j = h[m + 1];
            S gain = P[j] - P[i] + added * (j - i);
            if (sign > 0 ? gain > 0 : gain < 0) lo_ = m + 1;
            else hi_ = m;
        }
        S v = at(h[lo_]);
        return (sign > 0 ? v > res : v < res) ? v : res;
    }

    // O(1) -- a[i] += v for every i (any sign)
    void addAll(T v) { added += v; }

    // O(1) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(int i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return T(at(i) - (i ? at(i - 1) : S(0)));
    }

    // O(1) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeSum(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeSum: needs 0 <= l <= r < n");
        return at(r) - (l ? at(l - 1) : S(0));
    }

    // O(1) -- a[0] + ... + a[n - 1]
    S sumAll() const { return at(n - 1); }

    // O(logN) -- max over i of a[0] + ... + a[i] (a non-empty prefix)
    S maxPrefixSumStartingAtIdx0() const { return best(up, 1, at(n - 1)); }

    // O(logN) -- min over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    S minSuffixSumEndingAtLastIdx() const { return at(n - 1) - best(up, 1, S(0)); }

    // O(logN) -- min over i of a[0] + ... + a[i] (a non-empty prefix)
    S minPrefixSumStartingAtIdx0() const { return best(lo, -1, at(n - 1)); }

    // O(logN) -- max over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    S maxSuffixSumEndingAtLastIdx() const { return at(n - 1) - best(lo, -1, S(0)); }

    // O(N) -- the whole array as it is now
    vector<T> getAll() const {
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = T(P[i] - (i ? P[i - 1] : S(0)) + added);
        return out;
    }
};
