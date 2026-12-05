DEBUG = False
debug = print if DEBUG else lambda *args, **kwargs: None


t = int(input())
from collections import defaultdict
import math
def solve():
    debug('-----------------')
    
    n = int(input())
    A = list(map(int, input().split()))
    res = 0
    suffCounts = defaultdict(int)
    debug(f'{A=}')

    pf = []
    curr = 0
    for v in A:
        curr += v
        pf.append(curr)
    
    def query(l, r):
        return pf[r] - (pf[l-1] if l else 0)
    
    suffCounts[A[-1]] += 1

    tot = sum(A)

    runningSuff = A[-1]

    for i in range(n - 2, -1, -1):
        debug('--')
        debug(f'{i=}')
        runningSuff += A[i]
        X = query(0, i)
        debug(f'{X=}')

        Z = ((tot - X) / (X + 1)) if X != -1 else math.inf
        
        if X == -1:
            debug(f'x is -1')
            if tot == -1:
                remain = n - i - 1
                splits = remain - 1
                res += splits
            suffCounts[runningSuff] += 1
            continue

        if Z == math.inf or Z != int(Z):
            suffCounts[runningSuff] += 1
            continue
        
        res += suffCounts[Z]
        # do not allow full suff
        if query(i + 1, n - 1) == Z:
            res -= 1
        suffCounts[runningSuff] += 1
        debug(f'{res=}')
    
    print(res)





for _ in range(t):
    solve()