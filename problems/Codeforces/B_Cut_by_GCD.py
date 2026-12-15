t = int(input())

# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/primes/Primes.py

# primeFactorize(360) -> [(2, 3), (3, 2), (5, 1)]        primeFactorize(1) -> []

from itertools import compress
from math import isqrt
import random
from math import gcd

# ============================================================== ONE BIG NUMBER (no setup, any x < 2^64)
_SMALL = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)

# O(log x) -- True if x is prime; deterministic Miller-Rabin, exact for every x < 2^64
def isPrime(x):
    if x < 2:
        return False
    for p in _SMALL:
        if x % p == 0:
            return x == p
    d, s = x - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % x == 0:
            continue
        y = pow(a, d, x)
        if y == 1 or y == x - 1:
            continue
        for _ in range(s - 1):
            y = y * y % x
            if y == x - 1:
                break
        else:
            return False
    return True

def _pollardRho(n):
    # a non-trivial factor of the composite n (randomized)
    if n % 2 == 0:
        return 2
    while True:
        c = random.randrange(1, n)
        x = y = random.randrange(0, n)
        d = 1
        while d == 1:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = gcd(abs(x - y), n)
        if d != n:
            return d

# about x^(1/4) expected (randomized) -- [(prime, exponent), ...] sorted by prime, for any 1 <= x < 2^64
def primeFactorize(x):
    if x < 1:
        raise ValueError(f"primeFactorize: needs x >= 1, got {x}")
    counts = {}
    for p in _SMALL:
        while x % p == 0:
            x //= p
            counts[p] = counts.get(p, 0) + 1
    stack = [x] if x > 1 else []
    while stack:
        m = stack.pop()
        if isPrime(m):
            counts[m] = counts.get(m, 0) + 1
        else:
            d = _pollardRho(m)
            stack += [d, m // d]
    return sorted(counts.items())

import random
from math import inf
from math import gcd
def gen():
    a = random.randint(1, 200)
    b = random.randint(1, 200)
    return a,b
def brute(a, b):
    res = inf
    for c in range(1, 200):
        g1 = gcd(a, c)
        g2 = gcd(b, c)
        if g1 != g2:
            res = min(res, c)
    return res




def solve():
# def solve(a, b):
    # print('---')
    a, b = map(int,input().split())
    p1 = primeFactorize(a)
    p2 = primeFactorize(b)
    p1ToE = {}
    p2ToE = {}
    for p, e in p1:
        p1ToE[str(p)] = e
    for p, e in p2:
        p2ToE[str(p)] = e
    
    # print(p1ToE)
    # print(p2ToE)
    
    res = inf
    for p, e in p1:
        # print(f'{p=} {e=}')
        if str(p) not in p2ToE:
            # print(f'not in p2')
            res = min(res, p)
            continue
        e2 = p2ToE[str(p)]
        if e == e2:
            continue
        # print(f'different es in both')
        # mx = max(e, e2)
        mn = min(e, e2)
        res = min(res, p**(mn+1))
    
    for p, e in p2:
        if str(p) not in p1ToE:
            res = min(res, p)
            continue
        e1 = p1ToE[str(p)]
        if e == e1:
            continue
        # print(f'different es in both')
        # mx = max(e, e1)
        # res = min(res, p**mx)
        mn = min(e, e1)
        res = min(res, p**(mn+1))
    
    print(res if res != inf else -1)
    # return res
    


# for _ in range(1000):
#     testA, testB = gen()
#     bruteA = brute(testA, testB)
#     solveA = solve(testA, testB)
#     if bruteA != solveA:
#         print('fail')
#         print(f'{bruteA=} {solveA=} {testA=} {testB=}')
    
for _ in range(t):
    solve()