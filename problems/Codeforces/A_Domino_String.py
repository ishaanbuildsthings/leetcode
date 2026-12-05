t = int(input())

def solve():
    n = int(input())
    s = input()
    res = 0
    for i in range(n):
        if s[i] == s[0]:
            res += 1
        else:
            break
    print(res)


for _ in range(t):
    solve()