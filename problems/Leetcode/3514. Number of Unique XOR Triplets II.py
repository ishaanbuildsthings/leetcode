class Solution:
    def uniqueXorTriplets(self, nums: List[int]) -> int:
        
        nums = list(set(nums))
        
        pairs = set()
        for i in range(len(nums)):
            for j in range(i, len(nums)):
                pairs.add(nums[i] ^ nums[j])
        
        resSet = set()
        for pair in pairs:
            for num in nums:
                resSet.add(pair ^ num)
        
        return len(resSet)
        
#         @cache
#         def dp(i, xorToGo, remain):
#             if remain == 0 and xorToGo == 0:
#                 return True
#             if i == len(nums):
#                 return False
#             # ifCont
#             res = dp(i + 1, xorToGo, remain)
#             if remain and not res:
#                 ifTakeNewXor = nums[i] ^ xorToGo
#                 ifTake = dp(i, ifTakeNewXor, remain - 1)
#                 res = ifTake
#             return res
        
#         ans = 0
#         for value in range(0, max(nums) * 2 + 1):
#             if dp(0, value, 3):
#                 ans += 1
        
#         dp.cache_clear()
        
#         return ans
            