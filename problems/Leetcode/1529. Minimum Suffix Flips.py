class Solution:
    def minFlips(self, target: str) -> int:
        curr = res = 0
        for i, v in enumerate(target):
            if int(v) != curr:
                curr ^= 1
                res += 1
        return res