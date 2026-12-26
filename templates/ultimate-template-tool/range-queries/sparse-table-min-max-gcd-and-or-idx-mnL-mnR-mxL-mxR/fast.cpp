// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/sparse-table-min-max-gcd-and-or-idx-mnL-mnR-mxL-mxR/fast.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: andAll gcdAll maxAll minAll orAll pointGet rangeAndQuery rangeGcd rangeMax rangeMaxLeftmostIdx rangeMaxRightmostIdx rangeMin rangeMinLeftmostIdx rangeMinRightmostIdx rangeOrQuery
// @data-structure-type: sparse-table
// @complexities:
//   pointGet: 1
//   rangeAndQuery: 1
//   rangeGcd: log(U) ?
//   rangeMax: 1
//   rangeMaxLeftmostIdx: 1
//   rangeMaxRightmostIdx: 1
//   rangeMin: 1
//   rangeMinLeftmostIdx: 1
//   rangeMinRightmostIdx: 1
//   rangeOrQuery: 1
//   minAll: 1
//   maxAll: 1
//   gcdAll: log(U) ?
//   andAll: 1
//   orAll: 1
//   build: N*log(N)*log(U) ?
// @memory:
//   layout: none
//   node: a[1*N] mnL[1*N*log(N)] mnR[1*N*log(N)] mxL[1*N*log(N)] mxR[1*N*log(N)] g[1*N*log(N)] an[1*N*log(N)] orr[1*N*log(N)]
//   tags: none
//   other: none
//   note: the array, then per aggregate log(N) levels of up to N entries; an aggregate with a stored index keeps positions instead of values

// Static range min, max, gcd, AND and OR, plus the leftmost index of the min (mnL), the rightmost index of the min
// (mnR), the leftmost index of the max (mxL) and the rightmost index of the max (mxR), all O(1). Level k of a table
// covers every window of 2^k values; a range is the combine of the two largest power-of-two windows that fit, one
// starting at l and one ending at r (they overlap, which is fine for these). An aggregate with a stored index keeps
// the position of its min / max per window instead of the value, and reads the value from the array; on a tie the
// left window wins for the leftmost index, the right one for the rightmost. No updates. All indices 0-based, ranges
// inclusive. A gcd is a Euclid run, O(log U), so rangeGcd costs one of those and the build N log N of them.
// T is any integral type (int, long long, ...).
// FAST MODE drawbacks compared with template.cpp:
//   - sanitizers are skipped inside this template, so a bad access in it goes unreported
// Same public operations and answers, same limits; it needs GCC or Clang and C++17.
#ifdef __SSE2__
#include <immintrin.h>
#endif

// LEETCODE_NO_SANITIZE skips sanitizers in a function. It only changes anything where sanitizers run, like LeetCode: on
// Codeforces it compiles and does nothing.
// This template already uses it. To go further, put it on the one function with your hot loop:
//   LEETCODE_NO_SANITIZE long long maxSum(vector<int>& nums, int k) {
// A lambda needs its own: [&](int x) LEETCODE_NO_SANITIZE { ... }. It does not carry into anything that function calls.
// Inside a marked function use raw pointers and plain comparisons, not vector[] and min / max, or it can get slower.
// Bad memory accesses in a marked function go unreported.
#ifndef LEETCODE_NO_SANITIZE
#define LEETCODE_NO_SANITIZE __attribute__((no_sanitize("address"), no_sanitize("undefined")))
#endif
#define LEETCODE_NO_SANITIZE_INLINE LEETCODE_NO_SANITIZE __attribute__((always_inline)) inline

// A vector whose [] and size() always inline, even with sanitizers skipped (libstdc++ only; elsewhere a plain vector)
template <typename U>
struct HotVector : vector<U> {
    using vector<U>::vector;
    HotVector() = default;
    HotVector(const vector<U>& other) : vector<U>(other) {}
    HotVector(vector<U>&& other) : vector<U>(move(other)) {}
#ifdef __GLIBCXX__
    LEETCODE_NO_SANITIZE_INLINE typename vector<U>::reference operator[](size_t i) { return this->_M_impl._M_start[i]; }
    LEETCODE_NO_SANITIZE_INLINE typename vector<U>::const_reference operator[](size_t i) const { return this->_M_impl._M_start[i]; }
    LEETCODE_NO_SANITIZE_INLINE size_t size() const { return size_t(this->_M_impl._M_finish - this->_M_impl._M_start); }
#endif
};

template <typename T>
struct SparseMinMaxGcdAndOrIdx {
    int n;
    HotVector<T> a;
    HotVector<vector<T>> g, an, orr;  // tab[k][i] = that aggregate of a[i .. i + 2^k - 1]
    HotVector<vector<int>> mnL, mnR, mxL, mxR;  // idx[k][i] = where that min / max of a[i .. i + 2^k - 1] is

    LEETCODE_NO_SANITIZE static T gOf(T a, T b) { return std::gcd(a, b); }
    LEETCODE_NO_SANITIZE static T anOf(T a, T b) { return a & b; }
    LEETCODE_NO_SANITIZE static T orrOf(T a, T b) { return a | b; }
    LEETCODE_NO_SANITIZE int mnLOf(int i, int j) const { return a[i] <= a[j] ? i : j; }  // (leftmost min)
    LEETCODE_NO_SANITIZE int mnROf(int i, int j) const { return a[i] < a[j] ? i : j; }  // (rightmost min)
    LEETCODE_NO_SANITIZE int mxLOf(int i, int j) const { return a[i] >= a[j] ? i : j; }  // (leftmost max)
    LEETCODE_NO_SANITIZE int mxROf(int i, int j) const { return a[i] > a[j] ? i : j; }  // (rightmost max)

    // O(N log N log U) -- N log N gcds, each up to O(log U)
    explicit SparseMinMaxGcdAndOrIdx(const vector<T>& arr) : n((int)arr.size()), a(arr) {
        int levels = n ? 32 - __builtin_clz(n) : 1;
        g.assign(levels, vector<T>());
        g[0] = a;
        an.assign(levels, vector<T>());
        an[0] = a;
        orr.assign(levels, vector<T>());
        orr[0] = a;
        mnL.assign(levels, vector<int>(n));
        iota(mnL[0].begin(), mnL[0].end(), 0);
        mnR.assign(levels, vector<int>(n));
        iota(mnR[0].begin(), mnR[0].end(), 0);
        mxL.assign(levels, vector<int>(n));
        iota(mxL[0].begin(), mxL[0].end(), 0);
        mxR.assign(levels, vector<int>(n));
        iota(mxR[0].begin(), mxR[0].end(), 0);
        for (int k = 1; k < levels; k++) {
            int half = 1 << (k - 1), len = n - (1 << k) + 1;
            g[k].resize(len);
            for (int i = 0; i < len; i++) g[k][i] = gOf(g[k - 1][i], g[k - 1][i + half]);
            an[k].resize(len);
            for (int i = 0; i < len; i++) an[k][i] = anOf(an[k - 1][i], an[k - 1][i + half]);
            orr[k].resize(len);
            for (int i = 0; i < len; i++) orr[k][i] = orrOf(orr[k - 1][i], orr[k - 1][i + half]);
            mnL[k].resize(len);
            for (int p = 0; p < len; p++) mnL[k][p] = mnLOf(mnL[k - 1][p], mnL[k - 1][p + half]);
            mnR[k].resize(len);
            for (int p = 0; p < len; p++) mnR[k][p] = mnROf(mnR[k - 1][p], mnR[k - 1][p + half]);
            mxL[k].resize(len);
            for (int p = 0; p < len; p++) mxL[k][p] = mxLOf(mxL[k - 1][p], mxL[k - 1][p + half]);
            mxR[k].resize(len);
            for (int p = 0; p < len; p++) mxR[k][p] = mxROf(mxR[k - 1][p], mxR[k - 1][p + half]);
        }
    }

    // O(1) -- a[i]; needs 0 <= i < n, else throws out_of_range
    LEETCODE_NO_SANITIZE T pointGet(int i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return a[i];
    }

    // O(1) -- min of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    LEETCODE_NO_SANITIZE T rangeMin(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMin: needs 0 <= l <= r < n");
        int k = 31 - __builtin_clz(r - l + 1);
        return a[mnLOf(mnL[k][l], mnL[k][r - (1 << k) + 1])];
    }

    // O(1) -- the leftmost i in [l, r] where a[i] is the min of a[l..r]; needs 0 <= l <= r < n, else throws
    // out_of_range
    LEETCODE_NO_SANITIZE int rangeMinLeftmostIdx(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMinLeftmostIdx: needs 0 <= l <= r < n");
        int k = 31 - __builtin_clz(r - l + 1);
        return mnLOf(mnL[k][l], mnL[k][r - (1 << k) + 1]);
    }

    // O(1) -- the rightmost i in [l, r] where a[i] is the min of a[l..r]; needs 0 <= l <= r < n, else throws
    // out_of_range
    LEETCODE_NO_SANITIZE int rangeMinRightmostIdx(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMinRightmostIdx: needs 0 <= l <= r < n");
        int k = 31 - __builtin_clz(r - l + 1);
        return mnROf(mnR[k][l], mnR[k][r - (1 << k) + 1]);
    }

    // O(1) -- max of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    LEETCODE_NO_SANITIZE T rangeMax(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMax: needs 0 <= l <= r < n");
        int k = 31 - __builtin_clz(r - l + 1);
        return a[mxLOf(mxL[k][l], mxL[k][r - (1 << k) + 1])];
    }

    // O(1) -- the leftmost i in [l, r] where a[i] is the max of a[l..r]; needs 0 <= l <= r < n, else throws
    // out_of_range
    LEETCODE_NO_SANITIZE int rangeMaxLeftmostIdx(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMaxLeftmostIdx: needs 0 <= l <= r < n");
        int k = 31 - __builtin_clz(r - l + 1);
        return mxLOf(mxL[k][l], mxL[k][r - (1 << k) + 1]);
    }

    // O(1) -- the rightmost i in [l, r] where a[i] is the max of a[l..r]; needs 0 <= l <= r < n, else throws
    // out_of_range
    LEETCODE_NO_SANITIZE int rangeMaxRightmostIdx(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMaxRightmostIdx: needs 0 <= l <= r < n");
        int k = 31 - __builtin_clz(r - l + 1);
        return mxROf(mxR[k][l], mxR[k][r - (1 << k) + 1]);
    }

    // O(log U) -- gcd of |a[l]|, ..., |a[r]| (0 only if all are 0); needs 0 <= l <= r < n, else throws out_of_range
    LEETCODE_NO_SANITIZE T rangeGcd(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeGcd: needs 0 <= l <= r < n");
        int k = 31 - __builtin_clz(r - l + 1);
        return gOf(g[k][l], g[k][r - (1 << k) + 1]);
    }

    // O(1) -- a[l] & ... & a[r]; needs 0 <= l <= r < n, else throws out_of_range
    LEETCODE_NO_SANITIZE T rangeAndQuery(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAndQuery: needs 0 <= l <= r < n");
        int k = 31 - __builtin_clz(r - l + 1);
        return anOf(an[k][l], an[k][r - (1 << k) + 1]);
    }

    // O(1) -- a[l] | ... | a[r]; needs 0 <= l <= r < n, else throws out_of_range
    LEETCODE_NO_SANITIZE T rangeOrQuery(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeOrQuery: needs 0 <= l <= r < n");
        int k = 31 - __builtin_clz(r - l + 1);
        return orrOf(orr[k][l], orr[k][r - (1 << k) + 1]);
    }

    // O(1) -- min of the whole array a[0..n-1] (rangeMin(0, n - 1)); needs n >= 1, else throws out_of_range
    LEETCODE_NO_SANITIZE auto minAll() {
        if (n < 1) throw out_of_range("minAll: needs n >= 1");
        return rangeMin(0, n - 1);
    }

    // O(1) -- max of the whole array a[0..n-1] (rangeMax(0, n - 1)); needs n >= 1, else throws out_of_range
    LEETCODE_NO_SANITIZE auto maxAll() {
        if (n < 1) throw out_of_range("maxAll: needs n >= 1");
        return rangeMax(0, n - 1);
    }

    // O(log(U) ?) -- gcd of the whole array a[0..n-1] (rangeGcd(0, n - 1)); needs n >= 1, else throws out_of_range
    LEETCODE_NO_SANITIZE auto gcdAll() {
        if (n < 1) throw out_of_range("gcdAll: needs n >= 1");
        return rangeGcd(0, n - 1);
    }

    // O(1) -- AND of the whole array a[0..n-1] (rangeAndQuery(0, n - 1)); needs n >= 1, else throws out_of_range
    LEETCODE_NO_SANITIZE auto andAll() {
        if (n < 1) throw out_of_range("andAll: needs n >= 1");
        return rangeAndQuery(0, n - 1);
    }

    // O(1) -- OR of the whole array a[0..n-1] (rangeOrQuery(0, n - 1)); needs n >= 1, else throws out_of_range
    LEETCODE_NO_SANITIZE auto orAll() {
        if (n < 1) throw out_of_range("orAll: needs n >= 1");
        return rangeOrQuery(0, n - 1);
    }

};
