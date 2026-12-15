# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd/template.py
# @operations: getAll pointAdd pointAssign pointChmax pointChmin pointGet rangeAdd
# @data-structure-type: BIT
# @complexities:
#   getAll: N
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
#   other: none
#   note: a Fenwick tree over the difference array; a[i] is the prefix sum of differences up to i

# Range add, point get. All indices 0-based, ranges inclusive [l, r].
class RangeAddBIT:
    __slots__ = ("n", "tree")

    # O(N) -- linear Fenwick build over a[i] - a[i - 1]
    def __init__(self, arr):
        n = self.n = len(arr)
        tree = self.tree = [0] * (n + 1)
        prev = 0
        for i in range(1, n + 1):
            v = arr[i - 1]
            tree[i] += v - prev
            prev = v
            j = i + (i & -i)
            if j <= n:
                tree[j] += tree[i]

    def _add(self, i, v):
        tree, n = self.tree, self.n
        i += 1
        while i <= n:
            tree[i] += v
            i += i & -i

    # O(logN) -- a[i] for i in [l, r] += v; needs 0 <= l <= r < n, else IndexError
    def rangeAdd(self, l, r, v):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAdd: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        self._add(l, v)
        if r + 1 < self.n:
            self._add(r + 1, -v)

    # O(logN) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        tree = self.tree
        s = 0
        i += 1
        while i:
            s += tree[i]
            i &= i - 1
        return s

    # O(N) -- the whole array: undo the Fenwick sums on a copy (last index first: entry i was added into
    # i + lowbit(i) once complete), then one pass of running prefix sums
    def getAll(self):
        n = self.n
        d = self.tree[:]
        for i in range(n, 0, -1):
            j = i + (i & -i)
            if j <= n:
                d[j] -= d[i]
        out, s = [], 0
        for i in range(1, n + 1):
            s += d[i]
            out.append(s)
        return out

    # O(logN) -- a[i] += delta; needs 0 <= i < n, else IndexError
    def pointAdd(self, i, delta):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAdd: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self.rangeAdd(i, i, delta)

    # O(logN) -- a[i] = val; needs 0 <= i < n, else IndexError
    def pointAssign(self, i, val):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAssign: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self.rangeAdd(i, i, val - self.pointGet(i))

    # O(logN) -- a[i] = max(a[i], val); needs 0 <= i < n, else IndexError
    def pointChmax(self, i, val):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmax: needs 0 <= i < n, got i = {i}, n = {self.n}")
        cur = self.pointGet(i)
        if val > cur:
            self.rangeAdd(i, i, val - cur)

    # O(logN) -- a[i] = min(a[i], val); needs 0 <= i < n, else IndexError
    def pointChmin(self, i, val):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmin: needs 0 <= i < n, got i = {i}, n = {self.n}")
        cur = self.pointGet(i)
        if val < cur:
            self.rangeAdd(i, i, val - cur)

from math import gcd

t = int(input())
def solve():
    n, m = map(int,input().split())
    maxAllowed = m - 1
    A = list(map(int,input().split()))
    seg = RangeAddBIT(A)

    incAllRaw = n - 1 # can make everything go up by this
    incAllG = gcd(incAllRaw, m) # can actually make everything go up by this

    OPS_RAW = n
    OPS_G = pow(incAllRaw // incAllG, -1, m // incAllG)

    # print(f'{incAllG=}')

    res = [0] * n # ops per position

    incdAllByG = 0
    
    prevOps = 0

    for i in range(n):
        if i == n - 1:
            break

        val = seg.pointGet(i) % m
        remain = maxAllowed - val

        

        # how many times we inc all by g
        timesToIncAllG = remain // incAllG

        willReach = val + (timesToIncAllG * incAllG)

        if i != 0:
            prev = seg.pointGet(i-1) % m
            if prev < val:
                lineUp = val - prev
            else:
                lineUp = m - prev + val
            
            res[i] += lineUp
            seg.rangeAdd(0, n - 1, lineUp)
            seg.rangeAdd(i, i, -lineUp)


        gainAcross = timesToIncAllG * incAllG
        incdAllByG += timesToIncAllG

        seg.rangeAdd(0, n - 1, gainAcross)
    
    
    arr = seg.getAll()
    arr = [x % m for x in arr]
    # print(f'{arr=}')
    narr = []
    for i, v in enumerate(arr):
        diff = maxAllowed - v
        independentGains = (diff // incAllG)
        nv = v + (independentGains * incAllG)
        incdAllByG += independentGains
        res[i] -= independentGains * incAllG
        narr.append(nv)
    
    for i in range(n):
        res[i] += (OPS_G * incdAllByG)
        

    s = sorted(narr,reverse=True)
    answerSum = 0
    if len(s) == 1:
        answerSum = sum(narr)
    else:
        bottle = s[1]
        gains = maxAllowed - bottle
        answerSum = sum(narr) + (gains * (n - 1))
        res[narr.index(s[0])] += gains
    
    res = [x % m for x in res]
    print(answerSum)
    print(*res)

    # print(sum(narr))
    

for _ in range(t):
    solve()