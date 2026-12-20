n = int(input())
import math
currMod = 1
res = []
for v in range(1, n):
    if math.gcd(v, n) != 1:
        continue
    currMod = currMod * v % n
    res.append(v)

# print(res)
# print(currMod)

if currMod == 1:
    print(len(res))
    print(*res)
    exit()

res.remove(currMod)
print(len(res))
print(*res)