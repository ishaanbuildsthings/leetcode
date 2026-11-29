class Solution:
    def maxAbsoluteSum(self, nums: List[int]) -> int:
        bigPf=smallPf=0
        big=small=0
        for v in nums:
            bigPf = max(bigPf+v, 0)
            smallPf = min(smallPf+v, 0)
            big=max(big,bigPf)
            small=min(small,smallPf)
        return max(big, -1*small)