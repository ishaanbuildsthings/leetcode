def isPrime(n):
    if n < 2:
        return False
    smallPrimes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29)
    for p in smallPrimes:
        if n == p:
            return True
        if n % p == 0:
            return False
    d = n - 1
    s = 0
    while d & 1 == 0:
        d >>= 1
        s += 1
    for a in (2, 7, 61):
        if a >= n:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        composite = True
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                composite = False
                break
        if composite:
            return False
    return True

class Solution:
    def completePrime(self, num: int) -> bool:
        s = str(num)
        for take in range(1, len(s) + 1):
            pf = s[:take]
            print(pf)
            if not isPrime(int(pf)):
                return False
            sf = s[-take:]
            if not isPrime(int(sf)):
                return False

        

        return True
        
            