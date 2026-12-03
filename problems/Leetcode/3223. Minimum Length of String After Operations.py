class Solution:
    def minimumLength(self, s: str) -> int:
        c = Counter(s)
        res = 0
        for key in c:
            amt = c[key]
            res += 1 if amt % 2 else 2
        return res
                