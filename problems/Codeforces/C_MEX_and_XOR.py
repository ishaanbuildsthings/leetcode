from math import inf

t = int(input())



def xorAll(arr):
    xor = 0
    for v in arr:
        xor ^= v
    return xor

# print(xorAll([0,1,2,3,4,5,6]))

def mexAll(arr):
    if not arr:
        return 0
    aset = set(arr)
    for v in range(max(arr) + 2):
        if v not in aset:
            return v


def brute(n):
    arr = list(range(n))
    fmask = (1 << n) - 1
    res = inf
    resKept = None
    for mask in range(fmask + 1):
        kept = []
        removed = 0
        for i in range(n):
            if mask & (1 << i):
                kept.append(arr[i])
            else:
                removed += 1
        
        # print(f'{kept=}')
        # print(f'{removed=}')
        
        xor = xorAll(kept)
        mex = mexAll(kept)
        if xor == mex:
            if removed < res:
                resKept = kept
            res = min(res, removed)
    # print(f'res kept: {resKept}')
    # print(f'{res=}')
    return res
        
def solve():
    n = int(input())
    if n == 1:
        return 1
    if n == 2:
        return 2
    if n % 4 == 3:
        return 0
    if n % 4 == 0:
        return 1
    if n % 4 == 1:
        return 2
    return 2

# # brute(3)
# for n in range(1, 20):
#     realAns = solve(n)
#     brtueAns = brute(n)
#     if realAns != brtueAns:
#         print('fail')
    # print('-------')
    # print(f'{n=}')
    # answer = brute(n)
    # print(f'{answer=}')

# def solve():
#     n = int(input())


for _ in range(t):
    print(solve())