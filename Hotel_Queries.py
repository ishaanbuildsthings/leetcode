import sys
input = sys.stdin.readline
n, m = map(int, input().split())
hotels = list(map(int, input().split()))
reqs = list(map(int, input().split()))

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
    
    def _pointUpdate(self, nodeI, tl, tr, pos, diff):
        if tl == tr:
            self.tree[nodeI] = Node(self.tree[nodeI].mx + diff)
            return
        
        tm = (tl + tr) // 2
        if pos <= tm:
            self._pointUpdate(2 * nodeI, tl, tm, pos, diff)
        else:
            self._pointUpdate(2 * nodeI + 1, tm + 1, tr, pos, diff)
        
        self._pull(nodeI)
    
    def pointUpdate(self, pos, diff):
        self._pointUpdate(1, 0, self.n - 1, pos, diff)
    
    def _pull(self, nodeI):
        self.tree[nodeI] = self._agg(self.tree[2 * nodeI], self.tree[2 * nodeI + 1])
    
    def _agg(self, node1, node2):
        return Node(max(node1.mx, node2.mx))
    

    # find first one >= x
    def walk(self, nodeI, tl, tr, l, x):
        if tr < l:
            return self.n
        # fully in range
        if l <= tl:
            if self.tree[nodeI].mx < x:
                return self.n
            if tl == tr:
                return tl
        tm = (tl + tr) // 2
        left = self.walk(2 * nodeI, tl, tm, l, x)
        if left != self.n:
            return left
        return self.walk(2 * nodeI + 1, tm + 1, tr, l, x)
    
    def leftmostGteX(self, x):
        return self.walk(1, 0, self.n - 1, 0, x)


seg = Seg(hotels)
res = []

for req in reqs:
    # find leftmost gte x
    leftI = seg.leftmostGteX(req)
    if leftI == len(hotels):
        res.append(0)
    else:
        res.append(leftI + 1)
        seg.pointUpdate(leftI, -req)

print(*res)