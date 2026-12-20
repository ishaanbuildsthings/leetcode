# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/isSorted-pointAdd-pointAssign-pointChmax-pointChmin-pointGet/template.py

# @operations: getAll isSorted pointAdd pointAssign pointChmax pointChmin pointGet
# @data-structure-type: fastset
# @letters: same
# @complexities:
#   getAll: N
#   isSorted: log64(N)
#   pointAdd: log64(N)
#   pointAssign: log64(N)
#   pointChmax: log64(N)
#   pointChmin: log64(N)
#   pointGet: 1
#   build: N
# @memory:
#   layout: none
#   node: none
#   tags: none
#   other: a[1*N]
#   note: the set of drops is N / 64 + N / 4096 + ... 64-bit words (about N / 63)

# "Is a[l..r] sorted?" (non-decreasing: equal neighbors are fine) with point updates.
# A drop is an index i with a[i] > a[i + 1]. a[l..r] is sorted exactly when the first drop at or after l is at r or
# later.
# The drops are a bitset, with a bitset of its nonzero words above it, and so on: 64 children per node, so 3 levels
# cover 262144 indices, and finding the next drop is one lowest-set-bit per level. An update only touches the drops at
# i - 1 and i. Values: anything that compares.


class RangeIsSortedPointUpdates:
    __slots__ = ("n", "a", "levels")

    # O(N)
    def __init__(self, arr):
        self.a = a = list(arr)
        self.n = len(a)
        # levels[0]: bit i is set iff i is a drop
        size = self.n
        self.levels = levels = []
        while True:
            levels.append([0] * ((size + 63) // 64))
            if size <= 64:
                break
            size = (size + 63) // 64
        for i in range(self.n - 1):
            if a[i + 1] < a[i]:
                self._setDrop(i, True)

    #################### PUBLIC METHODS START HERE ####################

    # O(log64 N) -- is a[l..r] non-decreasing; needs 0 <= l <= r < n, else IndexError
    def isSorted(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"isSorted: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._nextDrop(l) >= r

    # O(1) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self.a[i]

    # O(N) -- the whole array (a copy)
    def getAll(self):
        return self.a[:]

    # O(log64 N) -- a[i] = val; needs 0 <= i < n, else IndexError
    def pointAssign(self, i, val):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAssign: needs 0 <= i < n, got i = {i}, n = {self.n}")
        a = self.a
        a[i] = val
        if i > 0:
            self._setDrop(i - 1, a[i] < a[i - 1])
        if i + 1 < self.n:
            self._setDrop(i, a[i + 1] < a[i])

    # O(log64 N) -- a[i] += delta; needs 0 <= i < n, else IndexError
    def pointAdd(self, i, delta):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAdd: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self.pointAssign(i, self.a[i] + delta)

    # O(log64 N) -- a[i] = max(a[i], val); needs 0 <= i < n, else IndexError
    def pointChmax(self, i, val):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmax: needs 0 <= i < n, got i = {i}, n = {self.n}")
        if self.a[i] < val:
            self.pointAssign(i, val)

    # O(log64 N) -- a[i] = min(a[i], val); needs 0 <= i < n, else IndexError
    def pointChmin(self, i, val):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmin: needs 0 <= i < n, got i = {i}, n = {self.n}")
        if val < self.a[i]:
            self.pointAssign(i, val)

    #################### INTERNALS ####################

    def _setDrop(self, i, isDrop):
        for level in self.levels:
            word, bit = level[i >> 6], 1 << (i & 63)
            level[i >> 6] = after = word | bit if isDrop else word & ~bit
            if (word != 0) == (after != 0):
                return  # the level above already says the right thing
            i >>= 6

    def _nextDrop(self, i):  # the first drop at an index >= i, or n if there is none
        levels = self.levels
        for h, level in enumerate(levels):
            if i >> 6 >= len(level):
                break
            rest = level[i >> 6] >> (i & 63)
            if rest:
                i += (rest & -rest).bit_length() - 1
                for lower in reversed(levels[:h]):  # down to the first one under it
                    word = lower[i]
                    i = i * 64 + (word & -word).bit_length() - 1
                return i
            i = (i >> 6) + 1
        return self.n
