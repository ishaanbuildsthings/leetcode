t = int(input())
from math import inf
def solve():
    n, x = map(int,input().split())
    A = list(map(int,input().split()))
    res = []
    # print('-------')

    def getScore(b):
        mx = -inf
        score = 0
        for i, v in enumerate(b):
            mx = max(mx, v)
            score += mx
        return score

    def solveForPf(pf):
        resScore = -inf
        for i in range(n):
            # first `i` elements, our value, the rest
            npf = pf[:i] + [x] + pf[i:]
            # print(npf)

            resScore = max(resScore, getScore(npf))
        resScore = max(resScore, getScore(pf + [x]))
        return resScore

        # if x > pf[0]:
        #     pf = [x] + pf
        # else:
        #     pf = pf + [x]
        # mx = -inf
        # score = 0
        # for i, v in enumerate(pf):
        #     mx = max(mx, v)
        #     score += mx
        # return score

    for i in range(n):
        pf = A[:i+1]
        # print(pf)
        res.append(solveForPf(pf))
    # # if X is smaller we just put it at the end
    # if x < A[0]:
    #     mx = -inf
    #     tot = A[0]
    #     for i, v in enumerate(A):
    #         mx = max(mx, v)
    #         tot += mx
    #         res.append(tot)

    # else:
    #     # x is bigger goes at the start
    #     mx = x
    #     tot = x
    #     for i, v in enumerate(A):
    #         mx = max(mx, v)
    #         tot += mx
    #         res.append(tot)
    
    print(*res)

    



for _ in range(t):
    solve()