// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/convex-hull-arith-seq-both/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: addAll addArithSeqAll getAll maxAll minAll pointGet
// @data-structure-type: convex-hull
// @complexities:
//   addAll: 1
//   addArithSeqAll: 1
//   getAll: N
//   maxAll: log(N)
//   minAll: log(N)
//   pointGet: 1
//   build: N
// @memory:
//   layout: none
//   node: A[1*N] up[1*N] lo[1*N]
//   tags: none
//   other: none
//   note: the values you built with and the hull of their points (i, A[i])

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
    vector<int> up;  // indices on the upper hull of the points (i, A[i]), left to right
    vector<int> lo;  // the same for the lower hull

    // O(N)
    explicit ArithSeqHull(const vector<T>& a) : n((int)a.size()), A(a.begin(), a.end()) {
        up = hull(1);
        lo = hull(-1);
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

    // O(1) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(int i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return T(A[i] + g + gs * i);
    }

    // O(logN) -- max of the whole array
    S maxAll() const { return best(up, 1); }

    // O(logN) -- min of the whole array
    S minAll() const { return best(lo, -1); }

    // O(N) -- the whole array as it is now
    vector<T> getAll() const {
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = T(A[i] + g + gs * i);
        return out;
    }
};
