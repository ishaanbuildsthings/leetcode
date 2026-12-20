# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/isSorted-pointGet/template.py

# @operations: isSorted pointGet
# @data-structure-type: prefix-sum
# @letters: same
# @complexities:
#   isSorted: 1
#   pointGet: 1
#   build: N
# @memory:
#   layout: none
#   node: numDrops[1*N]
#   tags: none
#   other: arr[1*N]

# "Is arr[l..r] sorted?" (non-decreasing: equal neighbors are fine) on an array that never changes.
# A drop is an index i with arr[i] > arr[i + 1]. arr[l..r] is sorted exactly when there is no drop at l..r-1, so prefix
# counts of drops answer it. For non-increasing, build it on the reversed or negated array. Values: anything that
# compares.


class RangeIsSorted:
    __slots__ = ("n", "arr", "numDrops")

    # O(N)
    def __init__(self, arr):
        self.arr = arr
        self.n = len(arr)
        # numDrops[i]: how many drops are at indices < i
        self.numDrops = numDrops = [0] * self.n
        for i in range(1, self.n):
            numDrops[i] = numDrops[i - 1] + (arr[i] < arr[i - 1])

    # O(1) -- is arr[l..r] non-decreasing; needs 0 <= l <= r < n, else IndexError
    def isSorted(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"isSorted: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self.numDrops[l] == self.numDrops[r]

    # O(1) -- arr[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self.arr[i]
