import sys
input = sys.stdin.readline
n, m = map(int, input().split())
A = list(map(int, input().split()))

class Node:
    def __init__(self, mx):
        self.mx = mx

class Seg:
    def __init__(self, A):
        self.A = A[:]
        self.n = len(self.A)
        self.tree = [0] * (4 * self.n)
        self._build(1, 0, self.n - 1)

    def _build(self, nodeI, tl, tr):
        if tl == tr:
            self.tree[nodeI] = Node(self.A[tl])
            return
        tm = (tl + tr) // 2
        self._build(2 * nodeI, tl, tm)
        self._build(2 * nodeI + 1, tm + 1, tr)
        self._pull(nodeI)

    def _pointAssign(self, nodeI, tl, tr, pos, v):
        if tl == tr:
            self.tree[nodeI] = Node(v)
            return

        tm = (tl + tr) // 2
        if pos <= tm:
            self._pointAssign(2 * nodeI, tl, tm, pos, v)
        else:
            self._pointAssign(2 * nodeI + 1, tm + 1, tr, pos, v)

        self._pull(nodeI)

    def pointAssign(self, pos, v):
        self._pointAssign(1, 0, self.n - 1, pos, v)

    def _pull(self, nodeI):
        self.tree[nodeI] = self._agg(self.tree[2 * nodeI], self.tree[2 * nodeI + 1])

    def _agg(self, node1, node2):
        return Node(max(node1.mx, node2.mx))

    # first index >= l where "max < x" is violated, or n if it never is
    def walk(self, nodeI, tl, tr, l, x):
        if tr < l:
            return self.n
        if tl >= l:
            if self.tree[nodeI].mx < x:
                return self.n
            if tl == tr:
                return tl
        tm = (tl + tr) // 2
        left = self.walk(2 * nodeI, tl, tm, l, x)
        if left != self.n:
            return left
        return self.walk(2 * nodeI + 1, tm + 1, tr, l, x)

    # first index >= l with a[j] >= x, or n if there is none
    def leftmostGteX(self, l, x):
        return self.walk(1, 0, self.n - 1, l, x)


seg = Seg(A)
res = []

for _ in range(m):
    t, a, b = map(int, input().split())
    if t == 1:
        i, v = a, b
        seg.pointAssign(i, v)
    else:
        x, l = a, b
        j = seg.leftmostGteX(l, x)
        res.append(-1 if j == n else j)

print('\n'.join(map(str, res)))