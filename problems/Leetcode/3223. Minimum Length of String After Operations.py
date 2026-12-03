class Solution:
    def minimumLength(self, s: str) -> int:
        c = Counter(s)
        res = 0
        for key in c:
            amt = c[key]
            while amt >= 3:
                amt -= 2
            res += amt
        return res
                