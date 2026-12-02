class Solution:
    def countOfArrays(self, n: int, m: int, k: int) -> int:
        # odd odd = odd - odd - odd = odd
        # odd even = even - odd - even = odd
        # even even = even - even - even = even
        
        evens = m // 2
        odds = m - evens
        
        M = 10**9 + 7

        @cache
        def dp(i, prevEven, kSoFar):
            if i == n:
                return 1 if kSoFar == k else 0
            
            if kSoFar > k:
                return 0
            
            if prevEven:
                takeEven = dp(i + 1, True, kSoFar + 1) * evens
                takeOdd = dp(i + 1, False, kSoFar) * odds
                return (takeEven + takeOdd) % M
            
            takeEven = dp(i + 1, True, kSoFar) * evens
            takeOdd = dp(i + 1, False, kSoFar) * odds
            return (takeEven + takeOdd) % M
        
        return ((
        evens * dp(1, True, 0)
        ) + (
            odds * dp(1, False, 0)
        )) % M