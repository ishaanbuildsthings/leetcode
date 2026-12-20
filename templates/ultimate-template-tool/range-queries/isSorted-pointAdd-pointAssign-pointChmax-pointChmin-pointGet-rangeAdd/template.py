# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/isSorted-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd/template.py

# @operations: getAll isSorted pointAdd pointAssign pointChmax pointChmin pointGet rangeAdd
# @data-structure-type: BIT
# @complexities:
#   getAll: N
#   isSorted: log64(N)
#   pointAdd: log(N)
#   pointAssign: log(N)
#   pointChmax: log(N)
#   pointChmin: log(N)
#   pointGet: log(N)
#   rangeAdd: log(N)
#   build: N
# @memory:
#   layout: none
#   node: tree[1*N]
#   tags: none
#   other: diff[1*N]
#   note: the set of drops is N / 64 + N / 4096 + ... 64-bit words (about N / 63)

# "Is a[l..r] sorted?" (non-decreasing: equal neighbors are fine) with range adds and point updates.
# A drop is an index i with a[i] > a[i + 1]. a[l..r] is sorted exactly when the first drop at or after l is at r or
# later.
# Adding to a whole range leaves every difference inside it alone: only the two at its ends change. So we keep the
# differences, in a Fenwick tree to read a value back, and the drops as a bitset with a bitset of its nonzero words
# above it, and so on (64 children per node).

from itertools import accumulate


class RangeIsSortedRangeAdd:
    __slots__ = ("n", "diff", "tree", "levels")

    # O(N)
    def __init__(self, arr):
        self.n = n = len(arr)
        # diff[i] = a[i] - a[i - 1], diff[0] = a[0]; i - 1 is a drop iff diff[i] < 0
        self.diff = diff = [arr[i] - arr[i - 1] if i else arr[0] for i in range(n)]
        # levels[0]: bit i is set iff i is a drop
        size = self.n
        self.levels = levels = []
        while True:
            levels.append([0] * ((size + 63) // 64))
            if size <= 64:
                break
            size = (size + 63) // 64
        for i in range(1, n):
            if diff[i] < 0:
                self._setDrop(i - 1, True)
        self.tree = tree = [0] + diff  # Fenwick tree over diff
        for node in range(1, n + 1):
            parent = node + (node & -node)
            if parent <= n:
                tree[parent] += tree[node]

    #################### PUBLIC METHODS START HERE ####################

    # O(log64 N) -- is a[l..r] non-decreasing; needs 0 <= l <= r < n, else IndexError
    def isSorted(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"isSorted: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._nextDrop(l) >= r

    # O(logN) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        tree, total, node = self.tree, 0, i + 1
        while node:
            total += tree[node]
            node &= node - 1
        return total

    # O(N) -- the whole array
    def getAll(self):
        return list(accumulate(self.diff))

    # O(logN) -- a[i] += delta for i in [l, r]; needs 0 <= l <= r < n, else IndexError
    def rangeAdd(self, l, r, delta):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAdd: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        self._addToDiff(l, delta)
        if r + 1 < self.n:
            self._addToDiff(r + 1, -delta)

    # O(logN) -- a[i] = val; needs 0 <= i < n, else IndexError
    def pointAssign(self, i, val):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAssign: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self.rangeAdd(i, i, val - self.pointGet(i))

    # O(logN) -- a[i] += delta; needs 0 <= i < n, else IndexError
    def pointAdd(self, i, delta):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAdd: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self.rangeAdd(i, i, delta)

    # O(logN) -- a[i] = max(a[i], val); needs 0 <= i < n, else IndexError
    def pointChmax(self, i, val):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmax: needs 0 <= i < n, got i = {i}, n = {self.n}")
        if self.pointGet(i) < val:
            self.pointAssign(i, val)

    # O(logN) -- a[i] = min(a[i], val); needs 0 <= i < n, else IndexError
    def pointChmin(self, i, val):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmin: needs 0 <= i < n, got i = {i}, n = {self.n}")
        if val < self.pointGet(i):
            self.pointAssign(i, val)

    #################### INTERNALS ####################

    def _addToDiff(self, i, delta):
        self.diff[i] += delta
        tree, node, n = self.tree, i + 1, self.n
        while node <= n:
            tree[node] += delta
            node += node & -node
        if i:
            self._setDrop(i - 1, self.diff[i] < 0)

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
