# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/pointAssign-pointGet-rangeInversions/template.py

# @operations: getAll pointAssign pointGet rangeInversions
# @data-structure-type: sqrt
# @values: offline
# @complexities:
#   getAll: N
#   pointAssign: sqrt(N)*log(N)
#   pointGet: 1
#   rangeInversions: sqrt(N)*log(N)
#   build: N*sqrt(N)
# @memory:
#   layout: none
#   node: sameChunk[1*N*sqrt(N)] chunksBefore[1*N] blockPairs[1*N]
#   tags: none
#   other: arr[1*N] values[1*N] ranks[1*N] sortedIndices[1*N] fromBlockStart[1*N] toBlockEnd[1*N]
#   note: N counts the array's distinct values plus every other value you list; array('i') rows; blocks of 4 * sqrt(array length), so about 65 MB for an array of 1e5 plus 1e5 other values

# Number of inversions in any range, with point updates. An inversion is a pair i < j with arr[i] > arr[j] (equal values
# don't count).
#   inv = RangeInversionsWithUpdates([3, 1, 2, 1], [5, 0])   # only 5 and 0 (or values already in arr) get assigned
#   inv.rangeInversions(0, 3) -> 4
#   inv.pointAssign(3, 5)                                    # 3 1 2 5
#   inv.rangeInversions(0, 3) -> 2
# The static version's blocks, with its two big tables kept as Fenwick trees over the blocks, so that one update only
# touches O(log N) rows of each. That log is the only extra cost. Values: anything that compares.

from array import array
from bisect import bisect_left, bisect_right, insort
from itertools import accumulate, groupby, repeat
from math import isqrt


class RangeInversionsWithUpdates:
    # O(N sqrt N) -- allValuesThatWillEverBeAssignedForOfflineCompression: every value pointAssign will ever get (any
    # order, duplicates fine, values already in arr can be left out)
    def __init__(self, arr, allValuesThatWillEverBeAssignedForOfflineCompression):
        self.arr = arr = list(arr)
        self.n = n = len(arr)
        # every value that can appear, sorted, distinct
        everyValue = sorted(arr + list(allValuesThatWillEverBeAssignedForOfflineCompression))
        self.values = values = [value for value, _ in groupby(everyValue)]
        self.numValues = numValues = len(values)
        self.chunkSize = chunkSize = max(1, isqrt(numValues))
        self.blockSize = blockSize = max(1, 4 * isqrt(n))
        self.numBlocks = numBlocks = (n + blockSize - 1) // blockSize
        # ranks[i]: the position of arr[i] in values
        self.ranks = ranks = list(map(bisect_left, repeat(values), arr))
        # each block's indices, sorted by value (ties: by index), and the ranks in that order
        self.sortedIndices = sortedIndices = []
        self.sortedRanks = sortedRanks = []
        # inversions from the start of i's block to i, and from i to the end of its block
        self.fromBlockStart = fromBlockStart = [0] * n
        self.toBlockEnd = toBlockEnd = [0] * n
        # Fenwick trees over the blocks. "how many ranks are < v" is split in two, so an update changes O(sqrt N) of a
        # row: chunksBefore[node][c] counts the ranks in the chunks of values before chunk c, and sameChunk[node][v] the
        # ranks in v's own chunk that are < v
        self.chunksBefore = chunksBefore = [None] * (numBlocks + 1)
        self.sameChunk = sameChunk = [None] * (numBlocks + 1)
        # blockPairs[node][j]: inversions between the node's blocks and a later block j
        self.blockPairs = blockPairs = [[0] * numBlocks for _ in range(numBlocks + 1)]

        prefixes = [array("i", bytes(4 * (numValues + 1)))]  # [b][v]: in the first b blocks, how many ranks are < v
        freq = [0] * numValues
        for b in range(numBlocks):
            start, end = b * blockSize, min(n, (b + 1) * blockSize)
            indices = sorted(range(start, end), key=ranks.__getitem__)
            sortedIndices.append(indices)
            sortedRanks.append([ranks[i] for i in indices])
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
            prefixes.append(array("i", accumulate(freq, initial=0)))
            # a node covers the blocks first..b
            node = b + 1
            first = node - (node & -node)
            numSmaller = array("i", map(int.__sub__, prefixes[node], prefixes[first]))
            chunksBefore[node] = before = numSmaller[::chunkSize]
            row = array("i")
            for c, count in enumerate(before):
                row.extend([x - count for x in numSmaller[c * chunkSize:(c + 1) * chunkSize]])
            sameChunk[node] = row

        for j in range(numBlocks):
            ranksAfter = [rank + 1 for rank in sortedRanks[j]]
            # notBigger[b]: pairs of an element of blocks 0..b-1 and one of block j that aren't inversions
            notBigger = [sum(map(prefixes[b].__getitem__, ranksAfter)) for b in range(j + 1)]
            pairs = [b * blockSize * len(ranksAfter) - notBigger[b] for b in range(j + 1)]
            for node in range(1, numBlocks + 1):
                first = node - (node & -node)
                if first < j:
                    blockPairs[node][j] = pairs[min(node, j)] - pairs[first]

    def _numSmallerInNode(self, node, rankList):
        # for every rank of the list: how many of the node's ranks are smaller; all added up
        chunkSize, before = self.chunkSize, self.chunksBefore[node]
        return sum(map(self.sameChunk[node].__getitem__,
            rankList)) + sum([before[rank // chunkSize] for rank in rankList])

    #################### PUBLIC METHODS START HERE ####################

    # O(N) -- the whole array, a copy
    def getAll(self):
        return list(self.arr)

    # O(1) -- arr[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self.arr[i]

    # O(sqrt N * log N) -- arr[i] = val; needs 0 <= i < n, else IndexError; val must be in the starting array or in the
    # constructor's list, else ValueError
    def pointAssign(self, i, val):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAssign: needs 0 <= i < n, got i = {i}, n = {self.n}")
        values, ranks, numBlocks = self.values, self.ranks, self.numBlocks
        oldRank, newRank = ranks[i], bisect_left(values, val)
        if newRank == self.numValues or values[newRank] != val:
            raise ValueError(f"pointAssign: {val} wasn't listed in the constructor")
        if oldRank == newRank:
            return
        block = i // self.blockSize
        start, end = block * self.blockSize, min(self.n, (block + 1) * self.blockSize)

        # pairs with the other blocks
        sortedRanks, blockPairs = self.sortedRanks, self.blockPairs
        for j in range(block):
            delta = bisect_right(sortedRanks[j], oldRank) - bisect_right(sortedRanks[j], newRank)
            if delta:
                node = j + 1
                while node <= numBlocks:
                    blockPairs[node][block] += delta
                    node += node & -node
        deltas = [(j, bisect_left(sortedRanks[j], newRank) - bisect_left(sortedRanks[j], oldRank))
                  for j in range(block + 1, numBlocks)]
        node = block + 1
        while node <= numBlocks:
            row = blockPairs[node]
            for j, delta in deltas:
                row[j] += delta
            node += node & -node

        # inversions inside the block: only the elements with a rank between the old and the new one matter
        # (sign: each of those before i stops or starts being bigger, each of those after i stops or starts being
        # smaller)
        fromBlockStart, toBlockEnd = self.fromBlockStart, self.toBlockEnd
        before, after = ranks[start:i], ranks[i + 1:end]
        change = sum([rank > newRank for rank in before]) - sum([rank > oldRank for rank in before])
        fromBlockStart[i] += change
        for j, rank in enumerate(after, i + 1):
            change += (newRank > rank) - (oldRank > rank)
            fromBlockStart[j] += change
        change = sum([rank < newRank for rank in after]) - sum([rank < oldRank for rank in after])
        toBlockEnd[i] += change
        for j in range(i - 1, start - 1, -1):
            change += (ranks[j] > newRank) - (ranks[j] > oldRank)
            toBlockEnd[j] += change

        # the counts by rank
        chunkSize = self.chunkSize
        node = block + 1
        while node <= numBlocks:
            row, beforeRow = self.sameChunk[node], self.chunksBefore[node]
            for rank, delta in ((oldRank, -1), (newRank, 1)):
                chunk = rank // chunkSize
                for v in range(rank + 1, min(self.numValues + 1, (chunk + 1) * chunkSize)):
                    row[v] += delta
                for c in range(chunk + 1, len(beforeRow)):
                    beforeRow[c] += delta
            node += node & -node

        # i's place in the block's sorted order
        self.arr[i] = val
        ranks[i] = newRank
        indices, blockRanks = self.sortedIndices[block], sortedRanks[block]
        k = indices.index(i)
        del indices[k], blockRanks[k]
        k = bisect_left(blockRanks, newRank)
        while k < len(indices) and blockRanks[k] == newRank and indices[k] < i:
            k += 1
        indices.insert(k, i)
        blockRanks.insert(k, newRank)

    # O(sqrt N * log N) -- how many inversions arr[l..r] has; needs 0 <= l <= r < n, else IndexError
    def rangeInversions(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeInversions: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        blockSize, ranks, fromBlockStart = self.blockSize, self.ranks, self.fromBlockStart
        leftBlock, rightBlock = l // blockSize, r // blockSize

        if leftBlock == rightBlock:
            # start..r, minus start..l-1, minus the pairs going from start..l-1 into l..r
            total = fromBlockStart[r]
            if l > leftBlock * blockSize:
                total -= fromBlockStart[l - 1]
                seenInRange = 0
                for i in self.sortedIndices[leftBlock]:
                    if i < l:
                        total -= seenInRange
                    elif i <= r:
                        seenInRange += 1
            return total

        leftRanks = [ranks[i] for i in self.sortedIndices[leftBlock] if i >= l]
        rightRanks = [ranks[i] for i in self.sortedIndices[rightBlock] if i <= r]
        total = self.toBlockEnd[l] + fromBlockStart[r]

        # the left part with the right part, both in sorted order
        smallerOnRight, rightCount = 0, len(rightRanks)
        for rank in leftRanks:
            while smallerOnRight < rightCount and rightRanks[smallerOnRight] < rank:
                smallerOnRight += 1
            total += smallerOnRight

        # the full blocks in the middle, firstMiddle..rightBlock-1: on their own, then with each part
        firstMiddle = leftBlock + 1
        if firstMiddle == rightBlock:
            return total
        total += sum(fromBlockStart[(firstMiddle + 1) * blockSize - 1:rightBlock * blockSize:blockSize])
        total += (rightBlock - firstMiddle) * blockSize * rightCount
        ranksAfter = [rank + 1 for rank in rightRanks]
        # Fenwick sum over the middle: the first rightBlock blocks minus the first firstMiddle (shared nodes cancel)
        high, low = rightBlock, firstMiddle
        while high != low:
            node, sign = (high, 1) if high > low else (low, -1)
            pairs = sum(self.blockPairs[node][firstMiddle + 1:rightBlock])
            withLeft, withRight = self._numSmallerInNode(node, leftRanks), self._numSmallerInNode(node, ranksAfter)
            total += sign * (pairs + withLeft - withRight)
            if sign == 1:
                high &= high - 1
            else:
                low &= low - 1
        return total
