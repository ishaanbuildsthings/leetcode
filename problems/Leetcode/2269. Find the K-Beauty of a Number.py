class Solution:
    def divisorSubstrings(self, num: int, k: int) -> int:
        res = 0
        s = str(num)
        # can use string building in low level lang, or even bitset could be good?
        for r in range(k - 1, len(s)):
            div = int(s[r - k + 1: r + 1])
            res += (div and num % (div) == 0)
        return res