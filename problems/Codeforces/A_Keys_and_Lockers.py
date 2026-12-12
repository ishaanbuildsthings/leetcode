from math import inf
t = int(input())

def solve():
    n = int(input())
    A = list(map(int, input().split()))
    resSmall = inf
    for v in A:
        if v % 3 == 2:
            continue
        resSmall = min(resSmall, v)
    print(-1 if resSmall == inf else resSmall)
    # resKey = None
    # for i, openedLocker in enumerate(A):
    #     key = i + 1
    #     if openedLocker % 3 == 2:
    #         continue
    #     if openedLocker < resSmall:
    #         resSmall = openedLocker
    #         resKey = key
    # if resSmall == inf:
    #     print(-1)
    # else:
    #     print(resKey)
for _ in range(t):
    solve()