t = int(input())
MX = 1099
dp = [False] * (MX + 1)
dp[0] = True
for val in [11, 111]:
    ndp = dp[:]
    for nsum in range(val, MX + 1):
        ndp[nsum] = ndp[nsum] or ndp[nsum - val]
    dp = ndp

# print(dp)
for _ in range(t):
    x = int(input())
    if x > 1099:
        print('YES')
        continue
    print('YES' if dp[x] else 'NO')
    