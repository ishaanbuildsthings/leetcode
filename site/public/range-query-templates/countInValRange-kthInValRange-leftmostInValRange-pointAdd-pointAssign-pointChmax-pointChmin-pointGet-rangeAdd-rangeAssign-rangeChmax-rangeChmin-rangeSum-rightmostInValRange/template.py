# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/countInValRange-kthInValRange-leftmostInValRange-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeAssign-rangeChmax-rangeChmin-rangeSum-rightmostInValRange/template.py
# @operations: countInValRange getAll kthInValRange leftmostInValRange pointAdd pointAssign pointChmax pointChmin pointGet rangeAdd rangeAssign rangeChmax rangeChmin rangeSum rightmostInValRange sumAll
# @data-structure-type: sqrt
# @complexities:
#   countInValRange: sqrt(N)*log(N)
#   getAll: N
#   kthInValRange: sqrt(N)*log(N)
#   leftmostInValRange: sqrt(N)*log(N)
#   pointAdd: sqrt(N)
#   pointAssign: sqrt(N)
#   pointChmax: sqrt(N)
#   pointChmin: sqrt(N)
#   pointGet: 1
#   rangeAdd: sqrt(N)*log(N)
#   rangeAssign: sqrt(N)*log(N)
#   rangeChmax: sqrt(N)*log(N)
#   rangeChmin: sqrt(N)*log(N)
#   rangeSum: sqrt(N)*log(N)
#   rightmostInValRange: sqrt(N)*log(N)
#   sumAll: sqrt(N)*log(N)
#   build: N*log(N)
# @memory:
#   layout: none
#   node: sortedBeforeTags[1*N] pfSum[1*N]
#   tags: lazyAdd[1*sqrt(N)] lazyChmin[1*sqrt(N)] lazyChmax[1*sqrt(N)]
#   other: valsBeforeTags[1*N] blockEnd[1*sqrt(N)]
#   note: sqrt(N) blocks, each with a sorted copy; the prefix sums (pfSum) are only built once rangeSum is first called, so you never pay for them otherwise; describes SqrtBlocks_PERFORMANT
# @original-file-url: https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/segment-trees/other-range-queries/rangeChmin-Chmax-Add-Assign-Sum-CountValRange-SqrtDecomp-RootNLogN.py


# ========================
# COMPLEXITIES

# O(n log n) build

# O(root n * log n) for:
# range add range chmin range chmax range sum range assign range count values in value range a...b

# O(root n) pointAssign

# O(1) point get

# ========================
# Improve TC from O(rootN*logN) to O(root(N log N)), these notes reference the SqrtBlocks_CLEAN_CODE implementation at
# the bottom for guidance.

# Technically, we can get O(n * root(n * log n)) for the range operations by making _refreshSortedBlockAndPfSum take
# rootN time normally we update some values in self.valsBeforeTags (unsorted space) directly, then refresh the block
# instead, we will modify sortedBeforeTag to store (value, indexInUnSortedSpace) instead of just values now when we want
# to update some positions in self.valsBeforeTags and then call refresh, instead we loop over sorted space any index
# (which we now have access to from the tuple) that is getting updated goes into one bucket, otherwise it goes into
# another bucket each of these two buckets have a sorted value range since it came from a sorted array for the bucket
# that gets updated, we apply our update operations, whether assign, add, chmin, chmax, it will stay sorted now we merge
# the two sorted lists back in O(rootN)

from bisect import bisect_left, bisect_right, insort
from math import isqrt

INF = float('inf')

class SqrtBlocks_PERFORMANT:
    # O(N log N)
    def __init__(self, arr):
        self.n = n = len(arr)
        self.blockSize = B = max(1, isqrt(n))
        self.numBlocks = nb = (n + B - 1) // B
        self.valsBeforeTags = list(arr)
        self.sortedBeforeTags = [sorted(self.valsBeforeTags[b * B:min((b + 1) * B, n)]) for b in range(nb)]
        self.blockEnd = [min((b + 1) * B, n) - 1 for b in range(nb)]
        self.blockSz = [len(x) for x in self.sortedBeforeTags]
        self.pfSum = [None] * nb
        self.sumReady = False # prefix sums cost O(root N) per rebuild; don't pay until rangeSum is used
        self.lazyAdd = [0] * nb
        self.lazyChmin = [INF] * nb  # the ceiling
        self.lazyChmax = [-INF] * nb # the floor

    def _buildPf(self, b):
        run = 0
        pf = []
        for v in self.sortedBeforeTags[b]:
            run += v
            pf.append(run)
        self.pfSum[b] = pf

    # O(root N log N) -- re-sort one block after its slots were edited directly
    def _refresh(self, b):
        self.sortedBeforeTags[b] = sorted(self.valsBeforeTags[b * self.blockSize:self.blockEnd[b] + 1])
        if self.sumReady:
            self._buildPf(b)

    # O(root N) -- bake the tags in and clear them. Branches on which tags are live:
    # a ceiling-only block clamps its sorted copy with one bisect plus a slice assignment.
    def _push(self, b):
        add = self.lazyAdd[b]
        chmin = self.lazyChmin[b]
        chmax = self.lazyChmax[b]
        if add == 0 and chmin == INF and chmax == -INF:
            return
        vals = self.valsBeforeTags
        lo = b * self.blockSize
        hi = self.blockEnd[b]
        srt = self.sortedBeforeTags[b]
        sz = len(srt)
        if chmin == chmax: # assigned block
            for i in range(lo, hi + 1):
                vals[i] = chmin
            srt[:] = [chmin] * sz
        elif add == 0 and chmax == -INF: # ceiling only
            for i in range(lo, hi + 1):
                if vals[i] > chmin: vals[i] = chmin
            cut = bisect_right(srt, chmin)
            if cut < sz: srt[cut:] = [chmin] * (sz - cut)
        elif add == 0 and chmin == INF: # floor only
            for i in range(lo, hi + 1):
                if vals[i] < chmax: vals[i] = chmax
            cut = bisect_left(srt, chmax)
            if cut: srt[:cut] = [chmax] * cut
        elif chmin == INF and chmax == -INF: # add only
            for i in range(lo, hi + 1):
                vals[i] += add
            for k in range(sz):
                srt[k] += add
        else:
            for i in range(lo, hi + 1):
                v = vals[i] + add
                if v < chmax: v = chmax
                elif v > chmin: v = chmin
                vals[i] = v
            for k in range(sz):
                v = srt[k] + add
                if v < chmax: v = chmax
                elif v > chmin: v = chmin
                srt[k] = v
        if self.sumReady:
            self._buildPf(b)
        self.lazyAdd[b] = 0
        self.lazyChmin[b] = INF
        self.lazyChmax[b] = -INF

    ################ PUBLIC METHODS START HERE ################

    # O(1) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        b = i // self.blockSize
        v = self.valsBeforeTags[i] + self.lazyAdd[b]
        cx = self.lazyChmax[b]
        if v < cx: return cx
        cn = self.lazyChmin[b]
        if v > cn: return cn
        return v

    # O(N) -- the whole array (each a[i] is O(1))
    def getAll(self):
        return [self.pointGet(i) for i in range(self.n)]

    # O(root N) -- one element moves in the sorted copy, so pop + insort, no re-sort; needs 0 <= i < n, else
    # IndexError
    def pointAssign(self, i, newVal):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAssign: needs 0 <= i < n, got i = {i}, n = {self.n}")
        b = i // self.blockSize
        self._push(b)
        vals = self.valsBeforeTags
        oldVal = vals[i]
        if oldVal == newVal:
            return
        vals[i] = newVal
        srt = self.sortedBeforeTags[b]
        srt.pop(bisect_left(srt, oldVal))
        insort(srt, newVal)
        if self.sumReady:
            self._buildPf(b)

    # O(root N log N) -- every slot in l...r becomes min(value, x) A block fully covered by the range takes the O(1)
    # tag path even when it is the first or last block -- ranges anchored at 0 or n-1 are common.; needs
    # 0 <= l <= r < n, else IndexError
    def rangeChmin(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeChmin: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if l > r: return
        B = self.blockSize
        vals = self.valsBeforeTags
        blockEnd = self.blockEnd
        lazyChmin = self.lazyChmin
        lazyChmax = self.lazyChmax
        bl = l // B
        br = r // B
        if bl != br or l != bl * B or r != blockEnd[bl]:
            if l > bl * B:
                self._push(bl)
                end = blockEnd[bl] if bl != br else r
                for i in range(l, end + 1):
                    if vals[i] > x: vals[i] = x
                self._refresh(bl)
                if bl == br: return
                bl += 1
            if br != bl - 1 and r < blockEnd[br] and br >= bl:
                self._push(br)
                for i in range(br * B, r + 1):
                    if vals[i] > x: vals[i] = x
                self._refresh(br)
                br -= 1
        for b in range(bl, br + 1):
            if lazyChmin[b] > x: lazyChmin[b] = x # drop the ceiling
            if lazyChmax[b] > x: lazyChmax[b] = x # and the floor, if the ceiling went below it

    # O(root N log N) -- every slot in l...r becomes max(value, x); needs 0 <= l <= r < n, else IndexError
    def rangeChmax(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeChmax: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if l > r: return
        B = self.blockSize
        vals = self.valsBeforeTags
        blockEnd = self.blockEnd
        lazyChmin = self.lazyChmin
        lazyChmax = self.lazyChmax
        bl = l // B
        br = r // B
        if bl != br or l != bl * B or r != blockEnd[bl]:
            if l > bl * B:
                self._push(bl)
                end = blockEnd[bl] if bl != br else r
                for i in range(l, end + 1):
                    if vals[i] < x: vals[i] = x
                self._refresh(bl)
                if bl == br: return
                bl += 1
            if br != bl - 1 and r < blockEnd[br] and br >= bl:
                self._push(br)
                for i in range(br * B, r + 1):
                    if vals[i] < x: vals[i] = x
                self._refresh(br)
                br -= 1
        for b in range(bl, br + 1):
            if lazyChmax[b] < x: lazyChmax[b] = x # raise the floor
            if lazyChmin[b] < x: lazyChmin[b] = x # and the ceiling, if the floor went above it

    # O(root N log N) -- every slot in l...r becomes x; needs 0 <= l <= r < n, else IndexError
    def rangeAssign(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAssign: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if l > r: return
        B = self.blockSize
        vals = self.valsBeforeTags
        blockEnd = self.blockEnd
        bl = l // B
        br = r // B
        if bl != br or l != bl * B or r != blockEnd[bl]:
            if l > bl * B:
                self._push(bl)
                end = blockEnd[bl] if bl != br else r
                for i in range(l, end + 1):
                    vals[i] = x
                self._refresh(bl)
                if bl == br: return
                bl += 1
            if br != bl - 1 and r < blockEnd[br] and br >= bl:
                self._push(br)
                for i in range(br * B, r + 1):
                    vals[i] = x
                self._refresh(br)
                br -= 1
        for b in range(bl, br + 1):
            self.lazyAdd[b] = 0
            self.lazyChmin[b] = x
            self.lazyChmax[b] = x

    # O(root N log N) -- every slot in l...r becomes value + diff; needs 0 <= l <= r < n, else IndexError
    def rangeAdd(self, l, r, diff):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAdd: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if l > r: return
        B = self.blockSize
        vals = self.valsBeforeTags
        blockEnd = self.blockEnd
        lazyAdd = self.lazyAdd
        lazyChmin = self.lazyChmin
        lazyChmax = self.lazyChmax
        bl = l // B
        br = r // B
        if bl != br or l != bl * B or r != blockEnd[bl]:
            if l > bl * B:
                self._push(bl)
                end = blockEnd[bl] if bl != br else r
                for i in range(l, end + 1):
                    vals[i] += diff
                self._refresh(bl)
                if bl == br: return
                bl += 1
            if br != bl - 1 and r < blockEnd[br] and br >= bl:
                self._push(br)
                for i in range(br * B, r + 1):
                    vals[i] += diff
                self._refresh(br)
                br -= 1
        for b in range(bl, br + 1):
            lazyAdd[b] += diff
            if lazyChmin[b] != INF: lazyChmin[b] += diff
            if lazyChmax[b] != -INF: lazyChmax[b] += diff

    # O(root N log N) -- count of slots in l...r whose value is in low...high; needs 0 <= l <= r < n, else IndexError
    def countInValRange(self, l, r, low, high):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"countInValRange: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if l > r: return 0
        B = self.blockSize
        vals = self.valsBeforeTags
        blockEnd = self.blockEnd
        sortedBeforeTags = self.sortedBeforeTags
        blockSz = self.blockSz
        lazyAdd = self.lazyAdd
        lazyChmin = self.lazyChmin
        lazyChmax = self.lazyChmax
        bl = l // B
        br = r // B
        res = 0
        # partial ends, scanned slot by slot
        if bl == br and (l > bl * B or r < blockEnd[bl]):
            add = lazyAdd[bl]; cn = lazyChmin[bl]; cx = lazyChmax[bl]
            if add == 0 and cn == INF and cx == -INF:
                for i in range(l, r + 1):
                    if low <= vals[i] <= high: res += 1
            else:
                for i in range(l, r + 1):
                    v = vals[i] + add
                    if v < cx: v = cx
                    elif v > cn: v = cn
                    if low <= v <= high: res += 1
            return res
        if l > bl * B:
            add = lazyAdd[bl]; cn = lazyChmin[bl]; cx = lazyChmax[bl]
            end = blockEnd[bl]
            if add == 0 and cn == INF and cx == -INF:
                for i in range(l, end + 1):
                    if low <= vals[i] <= high: res += 1
            else:
                for i in range(l, end + 1):
                    v = vals[i] + add
                    if v < cx: v = cx
                    elif v > cn: v = cn
                    if low <= v <= high: res += 1
            bl += 1
        if r < blockEnd[br]:
            add = lazyAdd[br]; cn = lazyChmin[br]; cx = lazyChmax[br]
            start = br * B
            if add == 0 and cn == INF and cx == -INF:
                for i in range(start, r + 1):
                    if low <= vals[i] <= high: res += 1
            else:
                for i in range(start, r + 1):
                    v = vals[i] + add
                    if v < cx: v = cx
                    elif v > cn: v = cn
                    if low <= v <= high: res += 1
            br -= 1
        # whole blocks, inline -- a method call per block costs more than the work
        for b in range(bl, br + 1):
            srt = sortedBeforeTags[b]
            sz = blockSz[b]
            if not sz: continue
            add = lazyAdd[b]; cn = lazyChmin[b]; cx = lazyChmax[b]
            if add == 0 and cn == INF and cx == -INF:            # untagged
                if high >= srt[sz - 1]:
                    res += sz if low <= srt[0] else sz - bisect_left(srt, low)
                elif low <= srt[0]:
                    res += bisect_right(srt, high)
                else:
                    res += bisect_right(srt, high) - bisect_left(srt, low)
                continue
            if add == 0 and cx == -INF: # ceiling only: value = min(stored, cn)
                if cn < low: continue # every value sits below the window
                if high >= cn: # the upper bound never binds
                    res += sz if low <= srt[0] else sz - bisect_left(srt, low)
                elif low <= srt[0]:  # high < cn, so the clamp never binds either
                    res += bisect_right(srt, high)
                else:
                    res += bisect_right(srt, high) - bisect_left(srt, low)
                continue
            if add == 0 and cn == INF: # floor only: value = max(stored, cx)
                if cx > high: continue # every value sits above the window
                if low <= cx: # the lower bound never binds
                    res += sz if high >= srt[sz - 1] else bisect_right(srt, high)
                elif high >= srt[sz - 1]:
                    res += sz - bisect_left(srt, low)
                else:
                    res += bisect_right(srt, high) - bisect_left(srt, low)
                continue
            if cn == cx: # assigned
                if low <= cn <= high: res += sz
                continue
            numLtFloor = 0 if cx == -INF else bisect_left(srt, cx - add)
            numGtCeil = 0 if cn == INF else sz - bisect_right(srt, cn - add)
            mid = sz - numLtFloor - numGtCeil
            if low <= cx <= high: res += numLtFloor
            if low <= cn <= high: res += numGtCeil
            if mid:
                L = numLtFloor
                R = L + mid
                res += bisect_right(srt, high - add, L, R) - bisect_left(srt, low - add, L, R)
        return res

    # O(root N log N) -- index of the k-th (1-indexed, left to right) i in [l, r] with low <= a[i] <= high, or -1; needs
    # 0 <= l <= r < n, else IndexError
    def kthInValRange(self, l, r, k, low, high):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"kthInValRange: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if high < low or k < 1:
            return -1
        B = self.blockSize
        for b in range(l // B, r // B + 1):
            start, end = b * B, min(b * B + B, self.n) - 1
            if l <= start and end <= r:  # a whole block: skip it if the k-th one is further right
                c = self.countInValRange(start, end, low, high)
                if k > c:
                    k -= c
                    continue
            for i in range(max(l, start), min(r, end) + 1):
                if low <= self.pointGet(i) <= high:
                    k -= 1
                    if not k:
                        return i
        return -1

    # O(root N log N) -- index of the first i in [l, r] with low <= a[i] <= high, or -1; needs 0 <= l <= r < n, else
    # IndexError
    def leftmostInValRange(self, l, r, low, high):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"leftmostInValRange: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self.kthInValRange(l, r, 1, low, high)

    # O(root N log N) -- index of the last i in [l, r] with low <= a[i] <= high, or -1; needs 0 <= l <= r < n, else
    # IndexError
    def rightmostInValRange(self, l, r, low, high):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rightmostInValRange: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self.kthInValRange(l, r, self.countInValRange(l, r, low, high), low, high)

    # O(root N log N) -- sum of l...r. assumes finite values; needs 0 <= l <= r < n, else IndexError
    def rangeSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if l > r: return 0
        if not self.sumReady: # first call: build every block's prefix sums
            self.sumReady = True
            for b in range(self.numBlocks):
                self._buildPf(b)
        B = self.blockSize
        vals = self.valsBeforeTags
        blockEnd = self.blockEnd
        sortedBeforeTags = self.sortedBeforeTags
        pfSum = self.pfSum
        lazyAdd = self.lazyAdd
        lazyChmin = self.lazyChmin
        lazyChmax = self.lazyChmax
        bl = l // B
        br = r // B
        res = 0
        if bl == br and (l > bl * B or r < blockEnd[bl]):
            add = lazyAdd[bl]; cn = lazyChmin[bl]; cx = lazyChmax[bl]
            if add == 0 and cn == INF and cx == -INF:
                return sum(vals[l:r + 1])
            for i in range(l, r + 1):
                v = vals[i] + add
                if v < cx: v = cx
                elif v > cn: v = cn
                res += v
            return res
        if l > bl * B:
            add = lazyAdd[bl]; cn = lazyChmin[bl]; cx = lazyChmax[bl]
            end = blockEnd[bl]
            if add == 0 and cn == INF and cx == -INF:
                res += sum(vals[l:end + 1])
            else:
                for i in range(l, end + 1):
                    v = vals[i] + add
                    if v < cx: v = cx
                    elif v > cn: v = cn
                    res += v
            bl += 1
        if r < blockEnd[br]:
            add = lazyAdd[br]; cn = lazyChmin[br]; cx = lazyChmax[br]
            start = br * B
            if add == 0 and cn == INF and cx == -INF:
                res += sum(vals[start:r + 1])
            else:
                for i in range(start, r + 1):
                    v = vals[i] + add
                    if v < cx: v = cx
                    elif v > cn: v = cn
                    res += v
            br -= 1
        for b in range(bl, br + 1):
            srt = sortedBeforeTags[b]
            sz = len(srt)
            if not sz: continue
            pf = pfSum[b]
            add = lazyAdd[b]; cn = lazyChmin[b]; cx = lazyChmax[b]
            if add == 0 and cn == INF and cx == -INF:
                res += pf[sz - 1]
                continue
            if cn == cx:
                res += sz * cn
                continue
            numLtFloor = 0 if cx == -INF else bisect_left(srt, cx - add)
            numGtCeil = 0 if cn == INF else sz - bisect_right(srt, cn - add)
            mid = sz - numLtFloor - numGtCeil
            if numLtFloor: res += numLtFloor * cx
            if numGtCeil: res += numGtCeil * cn
            if mid:
                L = numLtFloor
                R = L + mid - 1
                res += pf[R] - (pf[L - 1] if L else 0) + add * mid
        return res

    # O(sqrt(N)) -- a[i] = max(a[i], val); needs 0 <= i < n, else IndexError
    def pointChmax(self, i, val):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmax: needs 0 <= i < n, got i = {i}, n = {self.n}")
        if val > self.pointGet(i):
            self.pointAssign(i, val)

    # O(sqrt(N)) -- a[i] = min(a[i], val); needs 0 <= i < n, else IndexError
    def pointChmin(self, i, val):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmin: needs 0 <= i < n, got i = {i}, n = {self.n}")
        if val < self.pointGet(i):
            self.pointAssign(i, val)

    # O(sqrt(N)) -- a[i] += delta; needs 0 <= i < n, else IndexError
    def pointAdd(self, i, delta):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAdd: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self.pointAssign(i, self.pointGet(i) + delta)

    # O(sqrt(N)*log(N)) -- sum of the whole array a[0..n-1] (rangeSum(0, n - 1)); needs n >= 1, else raises IndexError
    def sumAll(self):
        if self.n < 1:
            raise IndexError("sumAll: needs n >= 1")
        return self.rangeSum(0, self.n - 1)






# ================================================================================================
# ================================================================================================
# ================================================================================================
# CLEAN / EDUCATIONAL IMPLEMENTATION BELOW

from bisect import bisect_left, bisect_right
from math import isqrt, ceil

INF = float('inf')

class SqrtBlocks_CLEAN_CODE:
    # O(N log N)
    def __init__(self, arr):
        self.n = len(arr)
        self.blockSize = max(1, isqrt(self.n))
        self.numBlocks = ceil(self.n / self.blockSize)
        nb = self.numBlocks
        self.valsBeforeTags = arr[:]
        # every block will hold a list of its sorted values
        self.sortedBeforeTags = [None] * nb
        # every block holds a prefix sum of its sorted values
        self.pfSum = [None] * nb
        # pending add
        self.lazyAdd = [0] * nb
        self.lazyChmin = [INF] * nb
        self.lazyChmax = [-INF] * nb
        for b in range(nb):
            # rootN calls to a rootN * logN operation = N log N
            self._refreshSortedBlockAndPfSum(b)

    # O(Root(N) * log(N))
    # Re-sort one block and refresh its prefix sums. Call after editing valsBeforeTags slots directly.
    def _refreshSortedBlockAndPfSum(self, b):
        B = self.blockSize
        srt = sorted(self.valsBeforeTags[b * B:min((b + 1) * B, self.n)])
        self.sortedBeforeTags[b] = srt
        pf = []
        curr = 0
        for v in srt:
            curr += v
            pf.append(curr)
        self.pfSum[b] = pf
    
    # O(Root(N))
    # update both valsBeforeTags and sortedBeforeTags (and pfSum) to now have lazies applied we can update each of those
    # separately and safely, instead of updating valsBeforeTags and re-sorting since if we apply tags to a sorted list,
    # it stays sorted
    def _pushLaziesAndClearLazies(self, b):
        add, chmin, chmax = self.lazyAdd[b], self.lazyChmin[b], self.lazyChmax[b]
        # not required, prune
        if add == 0 and chmin == INF and chmax == -INF:
            return
        l = b * self.blockSize
        r = min(l + self.blockSize - 1, self.n - 1)
        for i in range(l, r + 1):
            self.valsBeforeTags[i] = self._valAfterTags(self.valsBeforeTags[i], add, chmin, chmax)
        curr = 0
        srt = self.sortedBeforeTags[b]
        pf = self.pfSum[b]
        for i, v in enumerate(srt):
            nval = self._valAfterTags(srt[i], add, chmin, chmax)
            srt[i] = nval
            curr += nval
            pf[i] = curr
        self.lazyAdd[b] = 0
        self.lazyChmin[b] = INF
        self.lazyChmax[b] = -INF

    # O(1) helper
    # used in both valsBeforeTags list and sortedBeforeTags
    def _valAfterTags(self, valBeforeTags, lazyAdd, lazyChmin, lazyChmax):
        nval = valBeforeTags + lazyAdd
        return self._clamp(nval, lazyChmin, lazyChmax)
    
    # O(1)
    def _clamp(self, val, chmin, chmax):
        if val < chmax:
            return chmax
        if val > chmin:
            return chmin
        return val
    
    # O(1) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        b = i // self.blockSize
        add, chmin, chmax = self.lazyAdd[b], self.lazyChmin[b], self.lazyChmax[b]
        valBeforeTag = self.valsBeforeTags[i]
        nval = valBeforeTag + add
        return self._clamp(nval, chmin, chmax)

    # O(N) -- the whole array (each a[i] is O(1))
    def getAll(self):
        return [self.pointGet(i) for i in range(self.n)]


    # O(sqrtN) -- a[i] = newVal; needs 0 <= i < n, else IndexError
    def pointAssign(self, i, newVal):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAssign: needs 0 <= i < n, got i = {i}, n = {self.n}")
        b = i // self.blockSize
        self._pushLaziesAndClearLazies(b)
        oldVal = self.valsBeforeTags[i]
        if oldVal == newVal:
            return
        self.valsBeforeTags[i] = newVal
        srt = self.sortedBeforeTags[b]
        srt.pop(bisect_left(srt, oldVal))
        insort(srt, newVal)
        pf = []
        curr = 0
        for v in srt:
            curr += v
            pf.append(curr)
        self.pfSum[b] = pf
    
    # O(root(N) * logN)
    # instead of manually writing chmin, chmax, assign, and add define a function which tells us how to update lazyTags,
    # and also how to update individual indices for the partials
    def _rangeApply(self, l, r, tagOp, indexOp):
        if l > r:
            return
        B = self.blockSize
        bl, br = l // B, r // B
        vals = self.valsBeforeTags
        if bl == br:
            self._pushLaziesAndClearLazies(bl)
            for i in range(l, r + 1):
                vals[i] = indexOp(vals[i])
            self._refreshSortedBlockAndPfSum(bl) # rootN*logN
            return
        
        # left partial
        self._pushLaziesAndClearLazies(bl)
        for i in range(l, bl * B + B):
            vals[i] = indexOp(vals[i])
        self._refreshSortedBlockAndPfSum(bl) # rootN * logN

        # full blocks
        for b in range(bl + 1, br):
            tagOp(b)
            
        # right partial
        self._pushLaziesAndClearLazies(br)
        for i in range(br * B, r + 1):
            vals[i] = indexOp(vals[i])

        self._refreshSortedBlockAndPfSum(br) # rootN * logN


    # O(Root(N) * logN) apply chmin to l...r; needs 0 <= l <= r < n, else IndexError
    def rangeChmin(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeChmin: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        def indexOp(val):
            return min(val, x)
        def tagOp(b):
            self.lazyChmin[b] = min(self.lazyChmin[b], x) # drop the ceiling
            if self.lazyChmax[b] > x:
                # and also drop the floor, if the ceiling dropped below the floor (now all values would be equal to x)
                self.lazyChmax[b] = x
        self._rangeApply(l, r, tagOp, indexOp)

    # O(Root(N) * logN) apply chmax to l...r; needs 0 <= l <= r < n, else IndexError
    def rangeChmax(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeChmax: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        def indexOp(val):
            return max(val, x)
        def tagOp(b):
            self.lazyChmax[b] = max(self.lazyChmax[b], x) # raise the floor
            if self.lazyChmin[b] < x:
                # and also raise the ceiling, if the floor rose above the ceiling (now all values would be equal to x)
                self.lazyChmin[b] = x
        self._rangeApply(l, r, tagOp, indexOp)
    
    # O(sqrtN logN) -- a[i] = x for i in [l, r]; needs 0 <= l <= r < n, else IndexError
    def rangeAssign(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAssign: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        def indexOp(val):
            return x
        def tagOp(b):
            self.lazyAdd[b] = 0
            self.lazyChmax[b] = x
            self.lazyChmin[b] = x
        self._rangeApply(l, r, tagOp, indexOp)
    
    # O(sqrtN logN) -- a[i] += diff for i in [l, r]; needs 0 <= l <= r < n, else IndexError
    def rangeAdd(self, l, r, diff):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAdd: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        def indexOp(val):
            return val + diff
        # we had a pending add before and then a chmin/chmax, to add a new add after we can do this
        # I have an add and then a clamp. So I have a value in some range and I wanna add again. That'll put my value in
        # some new range. So I guess I could say CH min CH max is updated.
        def tagOp(b):
            self.lazyAdd[b] += diff
            self.lazyChmax[b] += diff
            self.lazyChmin[b] += diff
        self._rangeApply(l, r, tagOp, indexOp)
    
    # O(Root(N) * logN) count of values in range l...r and value range low...high; needs 0 <= l <= r < n, else
    # IndexError
    def countInValRange(self, l, r, low, high):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"countInValRange: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if l > r:
            return 0
        B = self.blockSize
        bl, br = l // B, r // B
        res = 0

        if bl == br:
            for i in range(l, r + 1):
                if low <= self.pointGet(i) <= high:
                    res += 1
            return res

        # left partial
        for i in range(l, bl * B + B):
            if low <= self.pointGet(i) <= high:
                res += 1
        # right partial
        for i in range(br * B, r + 1):
            if low <= self.pointGet(i) <= high:
                res += 1
        # full blocks
        for b in range(bl + 1, br):
            res += self._countInBlock(b, low, high)

        return res
    
    # O(logN) -- how many values of the whole block b are in low...high
    def _countInBlock(self, b, low, high):
        res = 0
        add, chmin, chmax = self.lazyAdd[b], self.lazyChmin[b], self.lazyChmax[b]
        srt = self.sortedBeforeTags[b]
        sz = len(srt)
        # we want to see how many values the floor actually affects (value is < floor)
        numValsLtFloor = 0 if chmax == -INF else bisect_left(srt, chmax - add)
        # and how many the ceiling affected
        numValsGtCeil = 0 if chmin == INF else sz - bisect_right(srt, chmin - add)
        numNotAffected = sz - numValsLtFloor - numValsGtCeil
        # every value the floor touched now reads exactly chmax, so one comparison settles all of them
        if low <= chmax <= high:
            res += numValsLtFloor
        # same for the ceiling
        if low <= chmin <= high:
            res += numValsGtCeil
        # the untouched middle reads stored + add, so pull the value window back into stored space
        if numNotAffected:
            L = numValsLtFloor
            R = L + numNotAffected - 1
            res += bisect_right(srt, high - add, L, R + 1) - bisect_left(srt, low - add, L, R + 1)
        return res

    # O(Root(N) * logN) -- index of the k-th (1-indexed, left to right) i in [l, r] with low <= a[i] <= high, or -1;
    # needs 0 <= l <= r < n, else IndexError
    def kthInValRange(self, l, r, k, low, high):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"kthInValRange: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if high < low or k < 1:
            return -1
        B = self.blockSize
        for b in range(l // B, r // B + 1):
            start, end = b * B, min(b * B + B, self.n) - 1
            if l <= start and end <= r:  # a whole block: skip it if the k-th one is further right
                c = self._countInBlock(b, low, high)
                if k > c:
                    k -= c
                    continue
            for i in range(max(l, start), min(r, end) + 1):
                if low <= self.pointGet(i) <= high:
                    k -= 1
                    if not k:
                        return i
        return -1

    # O(Root(N) * logN) -- index of the first i in [l, r] with low <= a[i] <= high, or -1; needs 0 <= l <= r < n, else
    # IndexError
    def leftmostInValRange(self, l, r, low, high):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"leftmostInValRange: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self.kthInValRange(l, r, 1, low, high)

    # O(Root(N) * logN) -- index of the last i in [l, r] with low <= a[i] <= high, or -1; needs 0 <= l <= r < n, else
    # IndexError
    def rightmostInValRange(self, l, r, low, high):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rightmostInValRange: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self.kthInValRange(l, r, self.countInValRange(l, r, low, high), low, high)

    # O(Root(N) * logN) gets sum of l...r; needs 0 <= l <= r < n, else IndexError
    def rangeSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        if l > r:
            return 0
        B = self.blockSize
        bl, br = l // B, r // B
        vals = self.valsBeforeTags
        res = 0

        if bl == br:
            for i in range(l, r + 1):
                res += self.pointGet(i)
            return res
        
        # left partial
        for i in range(l, bl * B + B):
            res += self.pointGet(i)
        # right partial
        for i in range(br * B, r + 1):
            res += self.pointGet(i)
        # full blocks
        for b in range(bl + 1, br):
            add, chmin, chmax = self.lazyAdd[b], self.lazyChmin[b], self.lazyChmax[b]
            srt = self.sortedBeforeTags[b]
            pf = self.pfSum[b]
            sz = len(srt)
            # we want to see how many values the floor actually affects (value is < floor)
            numValsLtFloor = 0 if chmax == -INF else bisect_left(srt, chmax - add)
            # and how many the ceiling affected
            numValsGtCeil = 0 if chmin == INF else sz - bisect_right(srt, chmin - add)
            numNotAffected = sz - numValsLtFloor - numValsGtCeil
            if numValsLtFloor:
                res += numValsLtFloor * chmax
            if numValsGtCeil:
                res += numValsGtCeil * chmin
            if numNotAffected:
                L = numValsLtFloor
                R = L + numNotAffected - 1
                tot = pf[R] - (pf[L - 1] if L else 0)
                tot += add * numNotAffected
                res += tot
        
        return res

    # O(sqrt(N)) -- a[i] = max(a[i], val); needs 0 <= i < n, else IndexError
    def pointChmax(self, i, val):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmax: needs 0 <= i < n, got i = {i}, n = {self.n}")
        if val > self.pointGet(i):
            self.pointAssign(i, val)

    # O(sqrt(N)) -- a[i] = min(a[i], val); needs 0 <= i < n, else IndexError
    def pointChmin(self, i, val):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmin: needs 0 <= i < n, got i = {i}, n = {self.n}")
        if val < self.pointGet(i):
            self.pointAssign(i, val)

    # O(sqrt(N)) -- a[i] += delta; needs 0 <= i < n, else IndexError
    def pointAdd(self, i, delta):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAdd: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self.pointAssign(i, self.pointGet(i) + delta)
        

    # O(sqrt(N)*log(N)) -- sum of the whole array a[0..n-1] (rangeSum(0, n - 1)); needs n >= 1, else raises IndexError
    def sumAll(self):
        if self.n < 1:
            raise IndexError("sumAll: needs n >= 1")
        return self.rangeSum(0, self.n - 1)