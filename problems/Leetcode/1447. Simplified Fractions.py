class Solution:
    def simplifiedFractions(self, n: int) -> List[str]:
        res = []
        for top in range(1, n):
            for bottom in range(top + 1, n + 1):
                if math.gcd(top, bottom) == 1:
                    res.append(f'{top}/{bottom}')
        return res