t = int(input())

def solve():
    n = int(input())
    P = list(map(int, input().split()))
    res = 0
    A = []
    for i, v in enumerate(P):
        A.append((v, i))
    A.sort(reverse=True)
    # print(A)

    prev = 0
    for tup in A:
        tupVal, idx = tup
        dist = abs(idx - prev)
        res += dist
        prev = idx
    
    print(res)
for _ in range(t):
    solve()