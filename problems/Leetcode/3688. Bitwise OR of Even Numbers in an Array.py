class Solution:
    def evenNumberBitwiseORs(self, nums: List[int]) -> int:
        res = 0
        for v in nums:
            if not v % 2:
                res |= v
        return res