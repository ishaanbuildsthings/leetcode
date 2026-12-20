// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/pointGet-rangeInversions/fast.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: pointGet rangeInversions
// @data-structure-type: sqrt
// @letters: same
// @complexities:
//   pointGet: 1
//   rangeInversions: sqrt(N)
//   build: N*sqrt(N)
// @memory:
//   layout: none
//   node: numSmaller[1*N*sqrt(N)] between[1*N]
//   tags: none
//   other: arr[1*N] ranks[1*N] sortedIndices[1*N] fromBlockStart[1*N] toBlockEnd[1*N]
//   note: ints; blocks of 2 * sqrt(N), so about 65 MB in total for N = 1e5 and 180 MB for N = 2e5

// Number of inversions in any range of an array that never changes, answered online.
// An inversion is a pair i < j with a[i] > a[j] (equal values don't count).
//   RangeInversions<int> inv({3, 1, 2, 1});
//   inv.rangeInversions(0, 3) -> 4      (3,1) (3,2) (3,1) (2,1)
//   inv.rangeInversions(1, 3) -> 1      (2,1)
// A query is the full blocks in the middle, plus a part of the first block and a part of the last one. Inversions
// inside the middle are precomputed; a part with the middle is one lookup per element; the two parts with each other
// are a merge, since every block is already sorted. T: any type with < and ==.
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
    LEETCODE_NO_SANITIZE_INLINE typename vector<U>::const_reference operator[](size_t i) const {
        return this->_M_impl._M_start[i];
    }
    LEETCODE_NO_SANITIZE_INLINE size_t size() const { return size_t(this->_M_impl._M_finish - this->_M_impl._M_start); }
#endif
};

template <typename T>
struct RangeInversions {
    int n, blockSize, numBlocks;
    HotVector<T> arr;
    HotVector<int> ranks;               // ranks[i]: how many distinct values are smaller than a[i]
    HotVector<int> sortedIndices;       // each block's indices, sorted by value (ties: by index)
    HotVector<int> fromBlockStart;      // fromBlockStart[i]: inversions from the start of i's block to i
    HotVector<int> toBlockEnd;          // toBlockEnd[i]: inversions from i to the end of its block
    HotVector<vector<int>> numSmaller;  // numSmaller[b][v]: in the first b blocks, how many ranks are < v
    HotVector<vector<long long>> between;  // between[i][j]: inversions inside blocks i..j

    // O(N sqrt N)
    explicit RangeInversions(const vector<T>& a) : n((int)a.size()), arr(a) {
        blockSize = max(1, (int)(2 * sqrt((double)n)));
        numBlocks = (n + blockSize - 1) / blockSize;

        vector<T> values = a;
        sort(values.begin(), values.end());
        values.erase(unique(values.begin(), values.end()), values.end());
        int numValues = values.size();
        ranks.resize(n);
        for (int i = 0; i < n; i++) {
            ranks[i] = lower_bound(values.begin(), values.end(), a[i]) - values.begin();
        }

        sortedIndices.resize(n);
        iota(sortedIndices.begin(), sortedIndices.end(), 0);
        fromBlockStart.assign(n, 0);
        toBlockEnd.assign(n, 0);
        numSmaller.assign(numBlocks + 1, vector<int>(numValues + 1, 0));
        for (int b = 0; b < numBlocks; b++) {
            int start = blockStart(b), end = blockStart(b + 1);
            sort(sortedIndices.begin() + start, sortedIndices.begin() + end, [&](int i, int j) {
                return ranks[i] != ranks[j] ? ranks[i] < ranks[j] : i < j;
            });
            for (int i = start + 1; i < end; i++) {
                int bigger = 0;
                for (int j = start; j < i; j++) bigger += ranks[j] > ranks[i];
                fromBlockStart[i] = fromBlockStart[i - 1] + bigger;
            }
            for (int i = end - 2; i >= start; i--) {
                int smaller = 0;
                for (int j = i + 1; j < end; j++) smaller += ranks[j] < ranks[i];
                toBlockEnd[i] = toBlockEnd[i + 1] + smaller;
            }
            for (int i = start; i < end; i++) numSmaller[b + 1][ranks[i] + 1]++;
            for (int v = 0; v < numValues; v++) numSmaller[b + 1][v + 1] += numSmaller[b + 1][v];
            for (int v = 0; v <= numValues; v++) numSmaller[b + 1][v] += numSmaller[b][v];
        }

        between.assign(numBlocks, vector<long long>(numBlocks, 0));
        for (int j = 0; j < numBlocks; j++) {
            int start = blockStart(j), end = blockStart(j + 1);
            between[j][j] = fromBlockStart[end - 1];
            for (int i = 0; i < j; i++) {
                // blocks i..j-1 on their own, then their pairs with block j
                between[i][j] = between[i][j - 1] + between[j][j];
                for (int k = start; k < end; k++) between[i][j] += countBigger(i, j, ranks[sortedIndices[k]]);
            }
        }
    }

    // O(1) -- a[i]; needs 0 <= i < n, else throws out_of_range
    LEETCODE_NO_SANITIZE T pointGet(int i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return arr[i];
    }

    // O(sqrt N) -- how many inversions a[l..r] has; needs 0 <= l <= r < n, else throws out_of_range
    LEETCODE_NO_SANITIZE long long rangeInversions(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeInversions: needs 0 <= l <= r < n");
        int leftBlock = l / blockSize, rightBlock = r / blockSize;
        int leftStart = blockStart(leftBlock), leftEnd = blockStart(leftBlock + 1);

        if (leftBlock == rightBlock) {
            // start..r, minus start..l-1, minus the pairs going from start..l-1 into l..r
            long long total = fromBlockStart[r] - (l > leftStart ? fromBlockStart[l - 1] : 0);
            int seenInRange = 0;
            for (int k = leftStart; k < leftEnd; k++) {
                int i = sortedIndices[k];
                if (i < l) {
                    total -= seenInRange;
                } else if (i <= r) {
                    seenInRange++;
                }
            }
            return total;
        }

        int rightStart = blockStart(rightBlock), rightEnd = blockStart(rightBlock + 1);
        long long total = toBlockEnd[l] + fromBlockStart[r];
        int firstMiddle = leftBlock + 1;  // the full blocks are firstMiddle..rightBlock-1, maybe none
        if (firstMiddle < rightBlock) total += between[firstMiddle][rightBlock - 1];

        // the left part with the middle, and with the right part (both walked in sorted order)
        int rightPointer = rightStart, smallerOnRight = 0;
        for (int k = leftStart; k < leftEnd; k++) {
            int i = sortedIndices[k];
            if (i < l) continue;
            int rank = ranks[i];
            while (rightPointer < rightEnd && ranks[sortedIndices[rightPointer]] < rank) {
                smallerOnRight += sortedIndices[rightPointer] <= r;
                rightPointer++;
            }
            total += smallerOnRight + numSmaller[rightBlock][rank] - numSmaller[firstMiddle][rank];
        }
        // the middle with the right part
        for (int k = rightStart; k < rightEnd; k++) {
            int i = sortedIndices[k];
            if (i <= r) total += countBigger(firstMiddle, rightBlock, ranks[i]);
        }
        return total;
    }

private:
    LEETCODE_NO_SANITIZE int blockStart(int b) const { return min(n, b * blockSize); }

    // in blocks from..to-1, how many ranks are > rank
    LEETCODE_NO_SANITIZE int countBigger(int from, int to, int rank) const {
        int total = blockStart(to) - blockStart(from);
        return total - (numSmaller[to][rank + 1] - numSmaller[from][rank + 1]);
    }
};
