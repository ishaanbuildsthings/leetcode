# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/pointGet-rangeInversions/template.py

# @operations: pointGet rangeInversions
# @data-structure-type: sqrt
# @letters: same
# @complexities:
#   pointGet: 1
#   rangeInversions: sqrt(N)
#   build: N*sqrt(N)
# @memory:
#   layout: none
#   node: numSmaller[1*N*sqrt(N)] between[1*N]
#   tags: none
#   other: arr[1*N] ranks[1*N] sortedIndices[1*N] fromBlockStart[1*N] toBlockEnd[1*N]
#   note: array('i') rows; blocks of 4 * sqrt(N), so about 35 MB for N = 1e5

# Number of inversions in any range of an array that never changes, answered online.
# An inversion is a pair i < j with arr[i] > arr[j] (equal values don't count).
#   inv = RangeInversions([3, 1, 2, 1])
#   inv.rangeInversions(0, 3) -> 4      (3,1) (3,2) (3,1) (2,1)
#   inv.rangeInversions(1, 3) -> 1      (2,1)
# A query is the full blocks in the middle, plus a part of the first block and a part of the last one. Inversions inside
# the middle are precomputed; a part with the middle is one lookup per element; the two parts with each other are a
# merge, since every block is already sorted. Values: anything that compares.

from array import array
from bisect import bisect_left, bisect_right, insort
from itertools import accumulate, groupby, repeat
from math import isqrt


class RangeInversions:
    # O(N sqrt N)
    def __init__(self, arr):
        self.arr = arr
        self.n = n = len(arr)
        self.blockSize = blockSize = max(1, 4 * isqrt(n))
        self.numBlocks = numBlocks = (n + blockSize - 1) // blockSize
        values = [value for value, _ in groupby(sorted(arr))]
        # ranks[i]: how many distinct values are smaller than arr[i]
        self.ranks = ranks = list(map(bisect_left, repeat(values), arr))
        # each block's indices, sorted by value (ties: by index)
        self.sortedIndices = sortedIndices = []
        # inversions from the start of i's block to i, and from i to the end of its block
        self.fromBlockStart = fromBlockStart = [0] * n
        self.toBlockEnd = toBlockEnd = [0] * n
        # numSmaller[b][v]: in the first b blocks, how many ranks are < v
        self.numSmaller = numSmaller = [array("i", bytes(4 * (len(values) + 1)))]
        freq = [0] * len(values)
        # between[i][j]: inversions inside blocks i..j
        self.between = between = [[0] * numBlocks for _ in range(numBlocks)]

        for b in range(numBlocks):
            start, end = b * blockSize, min(n, (b + 1) * blockSize)
            sortedIndices.extend(sorted(range(start, end), key=ranks.__getitem__))
            seen = []
            total = 0
            for i in range(start, end):
                total += len(seen) - bisect_right(seen, ranks[i])
                insort(seen, ranks[i])
                fromBlockStart[i] = total
                freq[ranks[i]] += 1
            seen = []
            total = 0
            for i in range(end - 1, start - 1, -1):
                total += bisect_left(seen, ranks[i])
                insort(seen, ranks[i])
                toBlockEnd[i] = total
            numSmaller.append(array("i", accumulate(freq, initial=0)))

            # notBigger[i]: pairs of an element of blocks 0..i-1 and a later-or-equal one of block b
            ranksAfter = [ranks[i] + 1 for i in range(start, end)]
            notBigger = [sum(map(numSmaller[i].__getitem__, ranksAfter)) for i in range(b + 1)]
            inside = fromBlockStart[end - 1]
            between[b][b] = inside
            for i in range(b):
                pairs = (b - i) * blockSize * (end - start) - (notBigger[b] - notBigger[i])
                between[i][b] = between[i][b - 1] + inside + pairs

    #################### PUBLIC METHODS START HERE ####################

    # O(1) -- arr[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self.arr[i]

    # O(sqrt N) -- how many inversions arr[l..r] has; needs 0 <= l <= r < n, else IndexError
    def rangeInversions(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeInversions: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        blockSize, ranks, sortedIndices = self.blockSize, self.ranks, self.sortedIndices
        leftBlock, rightBlock = l // blockSize, r // blockSize
        leftStart, rightStart = leftBlock * blockSize, rightBlock * blockSize

        if leftBlock == rightBlock:
            # start..r, minus start..l-1, minus the pairs going from start..l-1 into l..r
            total = self.fromBlockStart[r]
            if l > leftStart:
                total -= self.fromBlockStart[l - 1]
                seenInRange = 0
                for i in sortedIndices[leftStart:leftStart + blockSize]:
                    if i < l:
                        total -= seenInRange
                    elif i <= r:
                        seenInRange += 1
            return total

        leftRanks = [ranks[i] for i in sortedIndices[leftStart:leftStart + blockSize] if i >= l]
        rightRanks = [ranks[i] for i in sortedIndices[rightStart:rightStart + blockSize] if i <= r]
        total = self.toBlockEnd[l] + self.fromBlockStart[r]

        # the full blocks in the middle: firstMiddle..rightBlock-1
        firstMiddle = leftBlock + 1
        if firstMiddle < rightBlock:
            total += self.between[firstMiddle][rightBlock - 1]
            low, high = self.numSmaller[firstMiddle], self.numSmaller[rightBlock]
            for rank in leftRanks:
                total += high[rank] - low[rank]
            middleSize = (rightBlock - firstMiddle) * blockSize
            for rank in rightRanks:
                total += middleSize - high[rank + 1] + low[rank + 1]

        # the left part with the right part, both in sorted order
        smallerOnRight, rightCount = 0, len(rightRanks)
        for rank in leftRanks:
            while smallerOnRight < rightCount and rightRanks[smallerOnRight] < rank:
                smallerOnRight += 1
            total += smallerOnRight
        return total
