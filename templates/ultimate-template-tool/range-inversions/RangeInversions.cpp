// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-inversions/RangeInversions.cpp
#include <bits/stdc++.h>
using namespace std;

// Number of inversions in any range of an array that never changes, answered online.
// An inversion is a pair i < j with a[i] > a[j] (equal values don't count).
//
// RangeInversions inv(a);       a: a vector of values that compare with each other: int, long long, negatives ok
// inv.rangeInversions(l, r)     inversions inside a[l..r], 0-indexed, both ends included, needs 0 <= l <= r < n, else throws
//
// RangeInversions inv(vector<int>{3, 1, 2, 1});
// inv.rangeInversions(0, 3) -> 4      (3,1) (3,2) (3,1) (2,1)
// inv.rangeInversions(1, 3) -> 1      (2,1)
//
// Build O(n sqrt n), query O(sqrt n)
// Memory O(n sqrt n): about 65 MB for n = 1e5, 180 MB for n = 2e5
struct RangeInversions {
    int n, blockSize, numBlocks;
    vector<int> ranks;               // ranks[i]: how many distinct values are smaller than a[i]
    vector<int> sortedIndices;       // each block's indices, sorted by value (ties: by index)
    vector<int> fromBlockStart;      // fromBlockStart[i]: inversions from the start of i's block to i
    vector<int> toBlockEnd;          // toBlockEnd[i]: inversions from i to the end of its block
    vector<vector<int>> numSmaller;  // numSmaller[b][v]: in the first b blocks, how many ranks are < v
    vector<vector<long long>> between;  // between[i][j]: inversions inside blocks i..j

    template <typename T>
    RangeInversions(const vector<T>& a) : n(a.size()) {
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

    long long rangeInversions(int l, int r) const {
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
    int blockStart(int b) const { return min(n, b * blockSize); }

    // in blocks from..to-1, how many ranks are > rank
    int countBigger(int from, int to, int rank) const {
        int total = blockStart(to) - blockStart(from);
        return total - (numSmaller[to][rank + 1] - numSmaller[from][rank + 1]);
    }
};
