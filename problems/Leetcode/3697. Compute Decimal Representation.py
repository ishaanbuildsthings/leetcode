class Solution:
    def decimalRepresentation(self, n: int) -> List[int]:
        res = []
        c = 0
        while n:
            lst = n % 10
            if lst:
                res.append(lst * (10**c))
            n //= 10
            c += 1
        return res[::-1]