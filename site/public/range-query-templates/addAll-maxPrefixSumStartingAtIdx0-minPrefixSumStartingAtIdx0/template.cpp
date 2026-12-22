// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSumStartingAtIdx0-minPrefixSumStartingAtIdx0/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: addAll getAll maxPrefixSumStartingAtIdx0 minPrefixSumStartingAtIdx0
// @data-structure-type: convex-hull
// @complexities:
//   addAll: 1
//   getAll: N
//   maxPrefixSumStartingAtIdx0: log(N)
//   minPrefixSumStartingAtIdx0: log(N)
//   build: N
// @memory:
//   layout: none
//   node: up[1*N] lo[1*N]
//   tags: none
//   other: P[1*N]
//   note: the prefix sums as built, plus the upper / lower hull of the points (i + 1, P[i]); addAll only moves the query direction

// Best prefix sum of the whole array: max / min over i of a[0] + ... + a[i], with addAll(v) (a[i] += v for every i).
// Why it works: adding v to every a[i] adds v * (i + 1) to the prefix sum P[i]. With added = the total of every addAll
// so far, P[i] = P0[i] + added * (i + 1), where P0 is the prefix sums you built with. The points (i + 1, P0[i]) never
// move, so the best P[i] is the hull point furthest in the direction (added, 1): the max is on the upper hull, the min
// on the lower hull, found by binary search. Adds may have any sign, in any order. T: int, long long, ...; every sum is
// kept in S (long long for small T); hull tests use __int128. For max / min over a range a[l..r], or for adds to a
// range, see the other prefix sum templates.
template <typename T>
struct PrefixSumHull {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    int n;
    S added = 0;  // the total of every addAll so far
    vector<S> P;  // P[i] = a[0] + ... + a[i], as built (before any add)
    vector<int> up;  // indices on the upper hull, left to right
    vector<int> lo;  // indices on the lower hull, left to right

    // O(N)
    explicit PrefixSumHull(const vector<T>& a) : n((int)a.size()), P(a.size()) {
        S s = 0;
        for (int i = 0; i < n; i++) P[i] = s += a[i];
        up = hull(1);
        lo = hull(-1);
    }

    // the upper (sign 1) or lower (sign -1) hull of the points (i + 1, P[i])
    vector<int> hull(int sign) const {
        vector<int> h;
        for (int i = 0; i < n; i++) {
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

    // max (sign 1) / min (sign -1) of P[i] + added * (i + 1) over the hull h
    S best(const vector<int>& h, int sign) const {
        int lo_ = 0, hi_ = (int)h.size() - 1;
        while (lo_ < hi_) {  // along the hull the value gets better, then stops: find where
            int m = (lo_ + hi_) / 2, i = h[m], j = h[m + 1];
            S gain = P[j] - P[i] + added * (j - i);
            if (sign > 0 ? gain > 0 : gain < 0) lo_ = m + 1;
            else hi_ = m;
        }
        return P[h[lo_]] + added * (h[lo_] + 1);
    }

    // O(1) -- a[i] += v for every i (any sign)
    void addAll(T v) { added += v; }

    // O(logN) -- max over i of a[0] + ... + a[i] (a non-empty prefix)
    S maxPrefixSumStartingAtIdx0() const { return best(up, 1); }

    // O(logN) -- min over i of a[0] + ... + a[i] (a non-empty prefix)
    S minPrefixSumStartingAtIdx0() const { return best(lo, -1); }

    // O(N) -- the whole array as it is now
    vector<T> getAll() const {
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = T(P[i] - (i ? P[i - 1] : S(0)) + added);
        return out;
    }
};
