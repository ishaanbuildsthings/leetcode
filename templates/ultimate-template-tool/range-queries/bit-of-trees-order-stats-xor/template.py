# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/bit-of-trees-order-stats-xor/template.py
# @operations: countGtX countGteX countInValRange countLtX countLteX countOccurrences getAll kthInValRange kthSmallest largestLtX largestLteX leftmostInValRange maxAll minAll pointAdd pointAssign pointChmax pointChmin pointGet rangeMax rangeMin rightmostInValRange smallestGtX smallestGteX xorGtX xorGteX xorInValRange xorLtX xorLteX
# @data-structure-type: bit-of-trees
# @complexities:
#   countGtX: log(N)*log(U)
#   countGteX: log(N)*log(U)
#   countInValRange: log(N)*log(U)
#   countLtX: log(N)*log(U)
#   countLteX: log(N)*log(U)
#   countOccurrences: log(N)*log(U)
#   getAll: N
#   kthInValRange: log(N)*log(U)
#   kthSmallest: log(N)*log(U)
#   largestLtX: log(N)*log(U)
#   largestLteX: log(N)*log(U)
#   leftmostInValRange: log(N)*log(U)
#   pointAdd: log(N)*log(U)
#   pointAssign: log(N)*log(U)
#   pointChmax: log(N)*log(U)
#   pointChmin: log(N)*log(U)
#   pointGet: 1
#   rangeMax: log(N)*log(U)
#   rangeMin: log(N)*log(U)
#   rightmostInValRange: log(N)*log(U)
#   smallestGtX: log(N)*log(U)
#   smallestGteX: log(N)*log(U)
#   xorGtX: log(N)*log(U)
#   xorGteX: log(N)*log(U)
#   xorInValRange: log(N)*log(U)
#   xorLtX: log(N)*log(U)
#   xorLteX: log(N)*log(U)
#   minAll: log(N)*log(U)
#   maxAll: log(N)*log(U)
#   build: N*log(N)*log(U)
# @memory:
#   layout: none
#   node: L[1*N*log(N)*log(U)] R[1*N*log(N)*log(U)] C[1*N*log(N)*log(U)] X[1*N*log(N)*log(U)]
#   tags: none
#   other: root[1*N] arr[1*N]
#   note: BIT over positions, each BIT node a dynamic value seg tree over [valLo, valHi] (U = its size); nodes are never freed, so each point update adds up to 2 log N log U of them

# a[l..r] as a sorted multiset, with point updates. A Fenwick tree (BIT) over positions: BIT node j is a dynamic value
# seg tree over [valLo, valHi] holding the values of a[j - lowbit(j) .. j - 1]. The multiset of a[l..r] is the BIT
# prefix of r + 1 minus the prefix of l, so a query walks down those ~2 log N value trees together (pos adds, neg
# subtracts). Values are integers; query arguments (x, lowVal, ...) can be anything.


class DynamicOrderStats:
    __slots__ = ('arr', 'n', 'vlo', 'vhi', 'root', 'L', 'R', 'C', 'X')

    # O(N log N log U) -- arr: the initial array (a list), 0-indexed; every value a[i] ever holds must lie in
    # [valLo, valHi] (any integers, negative is fine; U = valHi - valLo + 1)
    def __init__(self, arr, valLo, valHi):
        self.arr = list(arr)
        self.n = len(arr)
        self.vlo, self.vhi = valLo, valHi
        self.root = [0] * (self.n + 1)  # BIT node j's value tree (0: empty)
        self.L, self.R, self.C = [0], [0], [0]  # node 0 = the empty tree
        self.X = [0]  # xor of the values below with an odd count
        for i, v in enumerate(arr):
            self._add(i, v, 1)

    # O(1) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self.arr[i]

    # O(N) -- the whole array (a copy)
    def getAll(self):
        return list(self.arr)

    # O(logN logU) -- a[i] = v; needs 0 <= i < n, else IndexError
    def pointAssign(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAssign: needs 0 <= i < n, got i = {i}, n = {self.n}")
        old = self.arr[i]
        if v != old:
            self._add(i, old, -1)
            self._add(i, v, 1)
            self.arr[i] = v

    # O(logN logU) -- a[i] += v; needs 0 <= i < n, else IndexError
    def pointAdd(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAdd: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self.pointAssign(i, self.pointGet(i) + v)

    # O(logN logU) -- a[i] = max(a[i], v); needs 0 <= i < n, else IndexError
    def pointChmax(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmax: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self.pointAssign(i, max(self.pointGet(i), v))

    # O(logN logU) -- a[i] = min(a[i], v); needs 0 <= i < n, else IndexError
    def pointChmin(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmin: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self.pointAssign(i, min(self.pointGet(i), v))

    # O(logN * logU) -- # of i in [l, r] with a[i] == x; needs 0 <= l <= r < n, else IndexError
    def countOccurrences(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"countOccurrences: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self.countInValRange(l, r, x, x)

    # O(logN * logU) -- # of i in [l, r] with lowVal <= a[i] <= highVal; needs 0 <= l <= r < n, else IndexError
    def countInValRange(self, l, r, lowVal, highVal):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"countInValRange: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if lowVal > highVal:
            return 0
        return self._countBelow(l, r, highVal + 1) - self._countBelow(l, r, lowVal)

    # O(logN * logU) -- # of values < x in a[l..r]; needs 0 <= l <= r < n, else IndexError
    def countLtX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"countLtX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._countBelow(l, r, x)

    # O(logN * logU) -- # of values <= x in a[l..r]; needs 0 <= l <= r < n, else IndexError
    def countLteX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"countLteX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._countBelow(l, r, x + 1)

    # O(logN * logU) -- # of values > x in a[l..r]; needs 0 <= l <= r < n, else IndexError
    def countGtX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"countGtX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return r - l + 1 - self._countBelow(l, r, x + 1)

    # O(logN * logU) -- # of values >= x in a[l..r]; needs 0 <= l <= r < n, else IndexError
    def countGteX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"countGteX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return r - l + 1 - self._countBelow(l, r, x)

    # O(logN * logU) -- the k-th smallest of a[l..r] (k = 1 is the min); needs 0 <= l <= r < n and 1 <= k <= r - l + 1,
    # else
    # IndexError
    def kthSmallest(self, l, r, k):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"kthSmallest: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if not 1 <= k <= r - l + 1:
            raise IndexError(f"kthSmallest: needs 1 <= k <= r - l + 1, got k = {k}, r - l + 1 = {r - l + 1}")
        return self._kth(l, r, k)

    # O(logN * logU) -- min of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMin(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMin: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._kth(l, r, 1)

    # O(logN * logU) -- max of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMax(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMax: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._kth(l, r, r - l + 1)

    # O(logN * logU) -- smallest value >= x in a[l..r], or None; needs 0 <= l <= r < n, else IndexError
    def smallestGteX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"smallestGteX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        c = self._countBelow(l, r, x)
        return None if c == r - l + 1 else self._kth(l, r, c + 1)

    # O(logN * logU) -- smallest value > x in a[l..r], or None; needs 0 <= l <= r < n, else IndexError
    def smallestGtX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"smallestGtX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        c = self._countBelow(l, r, x + 1)
        return None if c == r - l + 1 else self._kth(l, r, c + 1)

    # O(logN * logU) -- largest value <= x in a[l..r], or None; needs 0 <= l <= r < n, else IndexError
    def largestLteX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"largestLteX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        c = self._countBelow(l, r, x + 1)
        return None if c == 0 else self._kth(l, r, c)

    # O(logN * logU) -- largest value < x in a[l..r], or None; needs 0 <= l <= r < n, else IndexError
    def largestLtX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"largestLtX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        c = self._countBelow(l, r, x)
        return None if c == 0 else self._kth(l, r, c)

    # O(log(N)*log(U)) -- min of the whole array a[0..n-1] (rangeMin(0, n - 1)); needs n >= 1, else raises IndexError
    def minAll(self):
        if self.n < 1:
            raise IndexError("minAll: needs n >= 1")
        return self.rangeMin(0, self.n - 1)

    # O(log(N)*log(U)) -- max of the whole array a[0..n-1] (rangeMax(0, n - 1)); needs n >= 1, else raises IndexError
    def maxAll(self):
        if self.n < 1:
            raise IndexError("maxAll: needs n >= 1")
        return self.rangeMax(0, self.n - 1)

    # O(logN * logU) -- index of the k-th (1-indexed, left to right) i in [l, r] with lowVal <= a[i] <= highVal, or -1;
    # needs 0 <= l <= r < n, else IndexError
    def kthInValRange(self, l, r, k, lowVal, highVal):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"kthInValRange: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if highVal < lowVal or k < 1:
            return -1
        if l:
            k += self.countInValRange(0, l - 1, lowVal, highVal)  # now the k-th of the whole array
        root, i, step = self.root, 0, 1 << self.n.bit_length() >> 1
        while step:  # walk down the BIT: a[0..i-1] always has fewer than k of them
            if i + step <= self.n:
                c = self._treeBelow(root[i + step], highVal + 1) - self._treeBelow(root[i + step], lowVal)
                if c < k:
                    k -= c
                    i += step
            step >>= 1
        return i if i <= r else -1

    # O(logN * logU) -- index of the first i in [l, r] with lowVal <= a[i] <= highVal, or -1; needs 0 <= l <= r < n,
    # else IndexError
    def leftmostInValRange(self, l, r, lowVal, highVal):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"leftmostInValRange: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self.kthInValRange(l, r, 1, lowVal, highVal)

    # O(logN * logU) -- index of the last i in [l, r] with lowVal <= a[i] <= highVal, or -1; needs 0 <= l <= r < n, else
    # IndexError
    def rightmostInValRange(self, l, r, lowVal, highVal):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rightmostInValRange: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self.kthInValRange(l, r, self.countInValRange(l, r, lowVal, highVal), lowVal, highVal)

    # ---- internals ----

    # a[i] = v gains d copies in every BIT node covering i
    def _add(self, i, v, d):
        j = i + 1
        while j <= self.n:
            self.root[j] = self._ins(self.root[j], v, d)
            j += j & -j

    # (trees to add, trees to subtract) for a[l..r]
    def _sides(self, l, r):
        root, pos, neg = self.root, [], []
        j = r + 1
        while j:
            pos.append(root[j])
            j &= j - 1
        j = l
        while j:
            neg.append(root[j])
            j &= j - 1
        return pos, neg

    # the k-th smallest of a[l..r], 1 <= k <= r - l + 1
    def _kth(self, l, r, k):
        return self._kthIn(*self._sides(l, r), k)

    # # of values < x in a[l..r]
    def _countBelow(self, l, r, x):
        if x <= self.vlo:
            return 0
        if x > self.vhi:
            return r - l + 1
        return self._belowIn(*self._sides(l, r), x)[0]

    # O(logN logU) -- xor of the values < x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n,
    # else IndexError
    def xorLtX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"xorLtX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._xorBelow(l, r, x)

    # O(logN logU) -- xor of the values <= x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n,
    # else IndexError
    def xorLteX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"xorLteX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._xorBelow(l, r, x + 1)

    # O(logN logU) -- xor of the values > x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n,
    # else IndexError
    def xorGtX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"xorGtX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._xorBelow(l, r, self.vhi + 1) ^ self._xorBelow(l, r, x + 1)

    # O(logN logU) -- xor of the values >= x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n,
    # else IndexError
    def xorGteX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"xorGteX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._xorBelow(l, r, self.vhi + 1) ^ self._xorBelow(l, r, x)

    # O(logN logU) -- xor of the a[i] in [l, r] with lowVal <= a[i] <= highVal (copies count); 0 if there are none;
    # needs 0 <= l <= r < n, else IndexError
    def xorInValRange(self, l, r, lowVal, highVal):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"xorInValRange: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if lowVal > highVal:
            return 0
        return self._xorBelow(l, r, highVal + 1) ^ self._xorBelow(l, r, lowVal)

    # xor of the values < x in a[l..r]
    def _xorBelow(self, l, r, x):
        if x <= self.vlo:
            return 0
        pos, neg = self._sides(l, r)[:2]
        L, R, X, res = self.L, self.R, self.X, 0
        if x > self.vhi:
            for t in pos + neg:
                res ^= X[t]
            return res
        nl, nh = self.vlo, self.vhi
        while nl != nh:
            mid = (nl + nh) >> 1
            if x <= mid:
                pos, neg, nh = [L[t] for t in pos if L[t]], [L[t] for t in neg if L[t]], mid
            else:  # the whole left half is below x
                for t in pos + neg:
                    res ^= X[L[t]]
                pos, neg, nl = [R[t] for t in pos if R[t]], [R[t] for t in neg if R[t]], mid + 1
        return res

    # ---- internals: walks over the value trees in pos (added) and neg (subtracted) ----

    # # of values < x in one value tree
    def _treeBelow(self, t, x):
        L, R, C = self.L, self.R, self.C
        if x <= self.vlo:
            return 0
        if x > self.vhi:
            return C[t]
        nl, nh, cnt = self.vlo, self.vhi, 0
        while t and nl != nh:
            mid = (nl + nh) >> 1
            if x <= mid:
                t, nh = L[t], mid
            else:
                cnt += C[L[t]]
                t, nl = R[t], mid + 1
        return cnt

    def _newNode(self):
        self.L.append(0), self.R.append(0), self.C.append(0), self.X.append(0)
        return len(self.C) - 1

    # tree t (0: a new one) with d more copies of v
    def _ins(self, t, v, d):
        L, R, C = self.L, self.R, self.C
        if not t:
            t = self._newNode()
        top, nl, nh = t, self.vlo, self.vhi
        while True:
            C[t] += d
            if d & 1:
                self.X[t] ^= v
            if nl == nh:
                return top
            mid = (nl + nh) >> 1
            if v <= mid:
                if not L[t]:
                    L[t] = self._newNode()
                t, nh = L[t], mid
            else:
                if not R[t]:
                    R[t] = self._newNode()
                t, nl = R[t], mid + 1

    def _total(self, pos, neg, A):
        return sum(A[t] for t in pos) - sum(A[t] for t in neg)

    # the k-th smallest value, 1 <= k <= the trees' count
    def _kthIn(self, pos, neg, k):
        L, R, C = self.L, self.R, self.C
        nl, nh = self.vlo, self.vhi
        while nl != nh:
            mid = (nl + nh) >> 1
            c = sum(C[L[t]] for t in pos) - sum(C[L[t]] for t in neg)
            if k <= c:
                pos, neg, nh = [L[t] for t in pos if L[t]], [L[t] for t in neg if L[t]], mid
            else:
                k -= c
                pos, neg, nl = [R[t] for t in pos if R[t]], [R[t] for t in neg if R[t]], mid + 1
        return nl

    # (# of values < x, their sum), valLo < x <= valHi
    def _belowIn(self, pos, neg, x):
        L, R, C = self.L, self.R, self.C
        nl, nh, cnt, sm = self.vlo, self.vhi, 0, 0
        while nl != nh:
            mid = (nl + nh) >> 1
            if x <= mid:
                pos, neg, nh = [L[t] for t in pos if L[t]], [L[t] for t in neg if L[t]], mid
            else:  # the whole left half is below x
                cnt += sum(C[L[t]] for t in pos) - sum(C[L[t]] for t in neg)
                pos, neg, nl = [R[t] for t in pos if R[t]], [R[t] for t in neg if R[t]], mid + 1
        return cnt, sm
