import sys
input = sys.stdin.readline
n = int(input())
A = list(map(int, input().split()))
queries = list(map(int, input().split()))

class Node:
    def __init__(self, nonZero):
        self.nonZero = nonZero 

class Seg:
    def __init__(self, A):
        self.A = A[:]
        self.n = len(self.A)
        self.tree = [0] * (4 * self.n)
        self._build(1, 0, self.n - 1)
        self.seen = 0

    def _build(self, nodeI, tl, tr):
        if tl == tr:
            self.tree[nodeI] = Node(1)
            return
        tm = (tl + tr) // 2
        self._build(2 * nodeI, tl, tm)
        self._build(2 * nodeI + 1, tm + 1, tr)
        self._pull(nodeI)

    def _pointUpdate(self, nodeI, tl, tr, pos):
        if tl == tr:
            self.tree[nodeI] = Node(0)
            return

        tm = (tl + tr) // 2
        if pos <= tm:
            self._pointUpdate(2 * nodeI, tl, tm, pos)
        else:
            self._pointUpdate(2 * nodeI + 1, tm + 1, tr, pos)

        self._pull(nodeI)

    def pointUpdate(self, pos):
        self._pointUpdate(1, 0, self.n - 1, pos)

    def _pull(self, nodeI):
        self.tree[nodeI] = self._agg(self.tree[2 * nodeI], self.tree[2 * nodeI + 1])

    def _agg(self, node1, node2):
        return Node(node1.nonZero + node2.nonZero)
    
    # find the very first index where the condition is violated, condition is we have < K absorbed
    def walk(self, nodeI, tl, tr, l, k):
        if tr < l:
            return self.n # sentinel
        if tl >= l:
            if self.seen + self.tree[nodeI].nonZero < k:
                self.seen += self.tree[nodeI].nonZero
                return self.n
            if tl == tr:
                return tl
        tm = (tl + tr) // 2
        left = self.walk(2 * nodeI, tl, tm, l, k)
        if left != self.n:
            return left
        return self.walk(2 * nodeI + 1, tm + 1, tr, l, k)
    
    def findI(self, k):
        self.seen = 0
        return self.walk(1, 0, self.n - 1, 0, k)





seg = Seg(A)
res = []

for q in queries:
    ans = seg.findI(q)
    res.append(A[ans])
    seg.pointUpdate(ans)

print(*res)