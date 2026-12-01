def isPrime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23):
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 7, 61):
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True

def genPrimes(n):
    s = [True]*(n+1)
    s[0] = s[1] = False
    for i in range(2, int(n**0.5)+1):
        if s[i]:
            step = i*i
            for j in range(step, n+1, i):
                s[j] = False
    return [i for i in range(n+1) if s[i]]
p = genPrimes(10**6)
pf = []
curr = 0
for v in p:
    curr += v
    if isPrime(curr):
        pf.append(curr)

import bisect

def largestLE(arr, n):
    i = bisect.bisect_right(arr, n) - 1
    if i >= 0:
        return arr[i]
    return None

class Solution:
    def largestPrime(self, n: int) -> int:
        lt = largestLE(pf, n)
        if lt is None:
            return 0
        return lt
        
        