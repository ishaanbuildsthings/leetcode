// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/sparse-table-min-max-and-or-idx-mnL-mnR-mxL-mxR/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: andAll maxAll minAll orAll pointGet rangeAndQuery rangeMax rangeMaxLeftmostIdx rangeMaxRightmostIdx rangeMin rangeMinLeftmostIdx rangeMinRightmostIdx rangeOrQuery
// @data-structure-type: sparse-table
// @complexities:
//   pointGet: 1
//   rangeAndQuery: 1
//   rangeMax: 1
//   rangeMaxLeftmostIdx: 1
//   rangeMaxRightmostIdx: 1
//   rangeMin: 1
//   rangeMinLeftmostIdx: 1
//   rangeMinRightmostIdx: 1
//   rangeOrQuery: 1
//   minAll: 1
//   maxAll: 1
//   andAll: 1
//   orAll: 1
//   build: N*log(N)
// @memory:
//   layout: none
//   node: a[1*N] mnL[1*N*log(N)] mnR[1*N*log(N)] mxL[1*N*log(N)] mxR[1*N*log(N)] an[1*N*log(N)] orr[1*N*log(N)]
//   tags: none
//   other: none
//   note: the array, then per aggregate log(N) levels of up to N entries; an aggregate with a stored index keeps positions instead of values

// Static range min, max, AND and OR, plus the leftmost index of the min (mnL), the rightmost index of the min (mnR),
// the leftmost index of the max (mxL) and the rightmost index of the max (mxR), all O(1). Level k of a table covers
// every window of 2^k values; a range is the combine of the two largest power-of-two windows that fit, one starting
// at l and one ending at r (they overlap, which is fine for these). An aggregate with a stored index keeps the
// position of its min / max per window instead of the value, and reads the value from the array; on a tie the left
// window wins for the leftmost index, the right one for the rightmost. No updates. All indices 0-based, ranges
// inclusive.
// T is any integral type (int, long long, ...).
template <typename T>
struct SparseMinMaxAndOrIdx {
    int n;
    vector<T> a;
    vector<vector<T>> an, orr;  // tab[k][i] = that aggregate of a[i .. i + 2^k - 1]
    vector<vector<int>> mnL, mnR, mxL, mxR;  // idx[k][i] = where that min / max of a[i .. i + 2^k - 1] is

    static T anOf(T a, T b) { return a & b; }
    static T orrOf(T a, T b) { return a | b; }
    int mnLOf(int i, int j) const { return a[i] <= a[j] ? i : j; }  // (leftmost min)
    int mnROf(int i, int j) const { return a[i] < a[j] ? i : j; }  // (rightmost min)
    int mxLOf(int i, int j) const { return a[i] >= a[j] ? i : j; }  // (leftmost max)
    int mxROf(int i, int j) const { return a[i] > a[j] ? i : j; }  // (rightmost max)

    // O(N log N)
    explicit SparseMinMaxAndOrIdx(const vector<T>& arr) : n((int)arr.size()), a(arr) {
        int levels = n ? 32 - __builtin_clz(n) : 1;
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
    T pointGet(int i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return a[i];
    }

    // O(1) -- min of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    T rangeMin(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMin: needs 0 <= l <= r < n");
        int k = 31 - __builtin_clz(r - l + 1);
        return a[mnLOf(mnL[k][l], mnL[k][r - (1 << k) + 1])];
    }

    // O(1) -- the leftmost i in [l, r] where a[i] is the min of a[l..r]; needs 0 <= l <= r < n, else throws
    // out_of_range
    int rangeMinLeftmostIdx(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMinLeftmostIdx: needs 0 <= l <= r < n");
        int k = 31 - __builtin_clz(r - l + 1);
        return mnLOf(mnL[k][l], mnL[k][r - (1 << k) + 1]);
    }

    // O(1) -- the rightmost i in [l, r] where a[i] is the min of a[l..r]; needs 0 <= l <= r < n, else throws
    // out_of_range
    int rangeMinRightmostIdx(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMinRightmostIdx: needs 0 <= l <= r < n");
        int k = 31 - __builtin_clz(r - l + 1);
        return mnROf(mnR[k][l], mnR[k][r - (1 << k) + 1]);
    }

    // O(1) -- max of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    T rangeMax(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMax: needs 0 <= l <= r < n");
        int k = 31 - __builtin_clz(r - l + 1);
        return a[mxLOf(mxL[k][l], mxL[k][r - (1 << k) + 1])];
    }

    // O(1) -- the leftmost i in [l, r] where a[i] is the max of a[l..r]; needs 0 <= l <= r < n, else throws
    // out_of_range
    int rangeMaxLeftmostIdx(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMaxLeftmostIdx: needs 0 <= l <= r < n");
        int k = 31 - __builtin_clz(r - l + 1);
        return mxLOf(mxL[k][l], mxL[k][r - (1 << k) + 1]);
    }

    // O(1) -- the rightmost i in [l, r] where a[i] is the max of a[l..r]; needs 0 <= l <= r < n, else throws
    // out_of_range
    int rangeMaxRightmostIdx(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMaxRightmostIdx: needs 0 <= l <= r < n");
        int k = 31 - __builtin_clz(r - l + 1);
        return mxROf(mxR[k][l], mxR[k][r - (1 << k) + 1]);
    }

    // O(1) -- a[l] & ... & a[r]; needs 0 <= l <= r < n, else throws out_of_range
    T rangeAndQuery(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAndQuery: needs 0 <= l <= r < n");
        int k = 31 - __builtin_clz(r - l + 1);
        return anOf(an[k][l], an[k][r - (1 << k) + 1]);
    }

    // O(1) -- a[l] | ... | a[r]; needs 0 <= l <= r < n, else throws out_of_range
    T rangeOrQuery(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeOrQuery: needs 0 <= l <= r < n");
        int k = 31 - __builtin_clz(r - l + 1);
        return orrOf(orr[k][l], orr[k][r - (1 << k) + 1]);
    }

    // O(1) -- min of the whole array a[0..n-1] (rangeMin(0, n - 1)); needs n >= 1, else throws out_of_range
    auto minAll() {
        if (n < 1) throw out_of_range("minAll: needs n >= 1");
        return rangeMin(0, n - 1);
    }

    // O(1) -- max of the whole array a[0..n-1] (rangeMax(0, n - 1)); needs n >= 1, else throws out_of_range
    auto maxAll() {
        if (n < 1) throw out_of_range("maxAll: needs n >= 1");
        return rangeMax(0, n - 1);
    }

    // O(1) -- AND of the whole array a[0..n-1] (rangeAndQuery(0, n - 1)); needs n >= 1, else throws out_of_range
    auto andAll() {
        if (n < 1) throw out_of_range("andAll: needs n >= 1");
        return rangeAndQuery(0, n - 1);
    }

    // O(1) -- OR of the whole array a[0..n-1] (rangeOrQuery(0, n - 1)); needs n >= 1, else throws out_of_range
    auto orAll() {
        if (n < 1) throw out_of_range("orAll: needs n >= 1");
        return rangeOrQuery(0, n - 1);
    }

};
