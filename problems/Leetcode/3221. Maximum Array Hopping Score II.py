class Solution:
    def maxScore(self, nums: List[int]) -> int:
        biggestOnRight = [0] * len(nums) # holds (num, index)
        big = -inf
        bigI = len(nums)
        for i in range(len(nums) - 1, -1, -1):
            biggestOnRight[i] = (big, bigI)
            if nums[i] > big:
                big = nums[i]
                bigI = i
        
        res = 0
        i = 0
        while i < len(nums) - 1:
            num, index = biggestOnRight[i]
            res += (index - i) * num
            i = index
        
        return res
        