from collections import deque
t = int(input())

def solve():
    n = int(input())
    s = input()
    res = 1 + sum(s[i] != s[i + 1] for i in range(n - 1))
    # print(f'{res=}')

    
    d = deque(s)
    for i in range(n):
        res = max(res, 1 + sum(d[i] != d[i+1] for i in range(n-1)))
        d.appendleft(d.pop())
    
    print(res)

for _ in range(t):
    solve()