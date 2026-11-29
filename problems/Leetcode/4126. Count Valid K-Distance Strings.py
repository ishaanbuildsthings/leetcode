class Solution:
    def countValidStrings(self, n: int, k: int) -> int:
        MOD = 10**9 + 7

        res = 26

        # print(26*25*26)
        for i in range(1, n):
            if i - k < 0:
                res *= 26
                res %= MOD
                continue
            res *= 25
            res %= MOD

        return res
                
            