class Solution:
    def findGCD(self, nums: List[int]) -> int:
        # can be one pass
        return math.gcd(min(nums), max(nums))