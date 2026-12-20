n, m = map(int, input().split())
res = set()
for _ in range(m):
    a, b = map(int,input().split())
    if a>b:
        a,b = b,a
    res.add((a,b))
print(len(res))