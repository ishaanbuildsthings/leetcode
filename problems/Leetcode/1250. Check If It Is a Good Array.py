class Solution:
    def isGoodArray(self, nums: List[int]) -> bool:
        g = nums[0]
        for i in range(1, len(nums)):
            g = gcd(g, nums[i])
        return g == 1