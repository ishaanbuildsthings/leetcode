class Solution:
    def candyDistribution(self, numAdults: int, numChildren: int) -> int:
        units = ceil((numChildren + 1) / 8)
        units2 = ceil((numChildren + numAdults + 1) / 12)
        ans = min(units, units2)
        return (ans - 1) * 5