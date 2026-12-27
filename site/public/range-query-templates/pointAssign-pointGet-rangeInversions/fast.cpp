// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/pointAssign-pointGet-rangeInversions/fast.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: getAll pointAssign pointGet rangeInversions
// @data-structure-type: sqrt
// @values: offline
// @complexities:
//   getAll: N
//   pointAssign: sqrt(N)*log(N)
//   pointGet: 1
//   rangeInversions: sqrt(N)*log(N)
//   build: N*sqrt(N)
// @memory:
//   layout: none
//   node: sameChunk[1*N*sqrt(N)] chunksBefore[1*N] blockPairs[1*N]
//   tags: none
//   other: arr[1*N] values[1*N] ranks[1*N] sortedIndices[1*N] fromBlockStart[1*N] toBlockEnd[1*N]
//   note: N counts the array's distinct values plus every other value you list; ints; blocks of 4 * sqrt(array length), so about 65 MB for an array of 1e5 plus 1e5 other values

// Number of inversions in any range, with point updates. An inversion is a pair i < j with a[i] > a[j] (equal values
// don't count).
//   RangeInversionsWithUpdates<int> inv({3, 1, 2, 1}, {5, 0});   // only 5 and 0 (or values already in a) get assigned
//   inv.rangeInversions(0, 3) -> 4
//   inv.pointAssign(3, 5);                                       // 3 1 2 5
//   inv.rangeInversions(0, 3) -> 2
// The static version's blocks, with its two big tables kept as Fenwick trees over the blocks, so that one update only
// touches O(log N) rows of each. That log is the only extra cost. T: any type with < and ==.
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
struct RangeInversionsWithUpdates {
    int n, blockSize, numBlocks, numValues, chunkSize;
    HotVector<T> arr, values;       // values: every value that can appear, sorted, distinct
    HotVector<int> ranks;           // ranks[i]: the position of a[i] in values
    HotVector<int> sortedIndices;   // each block's indices, sorted by value (ties: by index)
    HotVector<int> fromBlockStart;  // fromBlockStart[i]: inversions from the start of i's block to i
    HotVector<int> toBlockEnd;      // toBlockEnd[i]: inversions from i to the end of its block
    // Fenwick trees over the blocks. "how many ranks are < v" is split in two, so an update changes O(sqrt N) of a row:
    HotVector<vector<int>> chunksBefore;      // [node][c]: ranks in the chunks of values before chunk c
    HotVector<vector<int>> sameChunk;         // [node][v]: ranks in v's own chunk that are < v
    HotVector<vector<long long>> blockPairs;  // [node][j]: inversions between the node's blocks and a later block j

    // O(N sqrt N) -- allValuesThatWillEverBeAssignedForOfflineCompression: every value pointAssign will ever get (any
    // order, duplicates fine, values already in a can be left out)
    RangeInversionsWithUpdates(const vector<T>& a,
        const vector<T>& allValuesThatWillEverBeAssignedForOfflineCompression)
        : n((int)a.size()), arr(a), values(a) {
        const vector<T>& assigned = allValuesThatWillEverBeAssignedForOfflineCompression;
        values.insert(values.end(), assigned.begin(), assigned.end());
        sort(values.begin(), values.end());
        values.erase(unique(values.begin(), values.end()), values.end());
        numValues = values.size();
        chunkSize = max(1, (int)sqrt((double)numValues));
        blockSize = max(1, (int)(4 * sqrt((double)n)));
        numBlocks = (n + blockSize - 1) / blockSize;

        ranks.resize(n);
        for (int i = 0; i < n; i++) ranks[i] = lower_bound(values.begin(), values.end(), a[i]) - values.begin();
        sortedIndices.resize(n);
        iota(sortedIndices.begin(), sortedIndices.end(), 0);
        fromBlockStart.assign(n, 0);
        toBlockEnd.assign(n, 0);
        chunksBefore.assign(numBlocks + 1, vector<int>(numValues / chunkSize + 2, 0));
        sameChunk.assign(numBlocks + 1, vector<int>(numValues + 1, 0));
        blockPairs.assign(numBlocks + 1, vector<long long>(numBlocks, 0));
        vector<int> numSmaller(numValues + 1);  // of one block: how many ranks are < v
        for (int b = 0; b < numBlocks; b++) {
            int start = blockStart(b), end = blockStart(b + 1), node = b + 1;
            sort(sortedIndices.begin() + start, sortedIndices.begin() + end,
                [&](int i, int j) { return isBefore(i, j); });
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
            fill(numSmaller.begin(), numSmaller.end(), 0);
            for (int i = start; i < end; i++) numSmaller[ranks[i] + 1]++;
            for (int v = 0; v < numValues; v++) numSmaller[v + 1] += numSmaller[v];
            for (int v = 0; v <= numValues; v++) sameChunk[node][v] += numSmaller[v] - numSmaller[v - v % chunkSize];
            for (int c = 0; c * chunkSize <= numValues; c++) chunksBefore[node][c] += numSmaller[c * chunkSize];
            for (int i = end; i < n; i++) blockPairs[node][i / blockSize] += (end - start) - numSmaller[ranks[i] + 1];
            // a finished Fenwick node goes into its parent
            int parent = node + (node & -node);
            if (parent <= numBlocks) {
                for (int v = 0; v <= numValues; v++) sameChunk[parent][v] += sameChunk[node][v];
                for (int c = 0; c * chunkSize <= numValues; c++) chunksBefore[parent][c] += chunksBefore[node][c];
                for (int j = 0; j < numBlocks; j++) blockPairs[parent][j] += blockPairs[node][j];
            }
        }
    }

    // O(N) -- the whole array, a copy
    LEETCODE_NO_SANITIZE vector<T> getAll() const { return arr; }

    // O(1) -- a[i]; needs 0 <= i < n, else throws out_of_range
    LEETCODE_NO_SANITIZE T pointGet(int i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return arr[i];
    }

    // O(sqrt N * log N) -- a[i] = val; needs 0 <= i < n, else throws out_of_range; val must be in the starting array or
    // in the constructor's list, else throws invalid_argument
    LEETCODE_NO_SANITIZE void pointAssign(int i, T val) {
        if (i < 0 || i >= n) throw out_of_range("pointAssign: needs 0 <= i < n");
        int oldRank = ranks[i], newRank = lower_bound(values.begin(), values.end(), val) - values.begin();
        if (newRank == numValues || !(values[newRank] == val)) throw invalid_argument("pointAssign: val wasn't listed");
        if (oldRank == newRank) return;
        int block = i / blockSize, start = blockStart(block), end = blockStart(block + 1);

        // pairs with the other blocks
        for (int j = 0; j < numBlocks; j++) {
            if (j < block) {
                addPairs(j, block, numSmallerInBlock(j, oldRank + 1) - numSmallerInBlock(j, newRank + 1));
            } else if (j > block) {
                addPairs(block, j, numSmallerInBlock(j, newRank) - numSmallerInBlock(j, oldRank));
            }
        }
        // inversions inside the block
        int change = 0;
        for (int j = start; j < i; j++) change += (ranks[j] > newRank) - (ranks[j] > oldRank);
        fromBlockStart[i] += change;
        for (int j = i + 1; j < end; j++) {
            change += (newRank > ranks[j]) - (oldRank > ranks[j]);
            fromBlockStart[j] += change;
        }
        change = 0;
        for (int j = i + 1; j < end; j++) change += (ranks[j] < newRank) - (ranks[j] < oldRank);
        toBlockEnd[i] += change;
        for (int j = i - 1; j >= start; j--) {
            change += (ranks[j] > newRank) - (ranks[j] > oldRank);
            toBlockEnd[j] += change;
        }

        for (int node = block + 1; node <= numBlocks; node += node & -node) {
            addRank(node, oldRank, -1);
            addRank(node, newRank, 1);
        }
        arr[i] = val;
        ranks[i] = newRank;
        // slide i to its new place in the block's sorted order
        int k = find(sortedIndices.begin() + start, sortedIndices.begin() + end, i) - sortedIndices.begin();
        for (; k > start && isBefore(i, sortedIndices[k - 1]); k--) swap(sortedIndices[k], sortedIndices[k - 1]);
        for (; k + 1 < end && isBefore(sortedIndices[k + 1], i); k++) swap(sortedIndices[k], sortedIndices[k + 1]);
    }

    // O(sqrt N * log N) -- how many inversions a[l..r] has; needs 0 <= l <= r < n, else throws out_of_range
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
        vector<int> leftRanks, rightRanks;  // the two parts, sorted
        for (int k = leftStart; k < leftEnd; k++) {
            if (sortedIndices[k] >= l) leftRanks.push_back(ranks[sortedIndices[k]]);
        }
        for (int k = rightStart; k < rightEnd; k++) {
            if (sortedIndices[k] <= r) rightRanks.push_back(ranks[sortedIndices[k]]);
        }
        long long total = toBlockEnd[l] + fromBlockStart[r];

        // the left part with the right part
        int smallerOnRight = 0;
        for (int rank : leftRanks) {
            while (smallerOnRight < (int)rightRanks.size() && rightRanks[smallerOnRight] < rank) smallerOnRight++;
            total += smallerOnRight;
        }

        // the full blocks in the middle, firstMiddle..rightBlock-1: on their own, then with each part
        int firstMiddle = leftBlock + 1;
        if (firstMiddle == rightBlock) return total;
        for (int b = firstMiddle; b < rightBlock; b++) total += fromBlockStart[blockStart(b + 1) - 1];
        total += (long long)(rightStart - leftEnd) * (long long)rightRanks.size();
        auto useNode = [&](int node, int sign) {
            long long sum = 0;
            for (int j = firstMiddle + 1; j < rightBlock; j++) sum += blockPairs[node][j];
            for (int rank : leftRanks) sum += numSmallerInNode(node, rank);
            for (int rank : rightRanks) sum -= numSmallerInNode(node, rank + 1);
            total += sign * sum;
        };
        // Fenwick sum over the middle: the first rightBlock blocks minus the first firstMiddle (shared nodes cancel)
        int high = rightBlock, low = firstMiddle;
        for (; high > low; high &= high - 1) useNode(high, 1);
        for (; low > high; low &= low - 1) useNode(low, -1);
        return total;
    }

private:
    LEETCODE_NO_SANITIZE int blockStart(int b) const { return min(n, b * blockSize); }

    LEETCODE_NO_SANITIZE bool isBefore(int i, int j) const { return ranks[i] != ranks[j] ? ranks[i] < ranks[j] : i < j; }

    LEETCODE_NO_SANITIZE int numSmallerInNode(int node, int rank) const {
        return chunksBefore[node][rank / chunkSize] + sameChunk[node][rank];
    }

    LEETCODE_NO_SANITIZE int numSmallerInBlock(int b, int rank) const {
        auto begin = sortedIndices.begin() + blockStart(b), end = sortedIndices.begin() + blockStart(b + 1);
        return lower_bound(begin, end, rank, [&](int i, int bound) { return ranks[i] < bound; }) - begin;
    }

    LEETCODE_NO_SANITIZE void addPairs(int leftBlock, int rightBlock, int delta) {
        if (delta == 0) return;
        for (int node = leftBlock + 1; node <= numBlocks; node += node & -node) blockPairs[node][rightBlock] += delta;
    }

    LEETCODE_NO_SANITIZE void addRank(int node, int rank, int delta) {
        int chunk = rank / chunkSize, chunkEnd = min(numValues, (chunk + 1) * chunkSize - 1);
        for (int v = rank + 1; v <= chunkEnd; v++) sameChunk[node][v] += delta;
        for (int c = chunk + 1; c < (int)chunksBefore[node].size(); c++) chunksBefore[node][c] += delta;
    }
};
