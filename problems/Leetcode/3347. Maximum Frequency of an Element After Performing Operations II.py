class Solution:
    def maxFrequency(self, nums: List[int], k: int, numOperations: int) -> int:
        
        c = Counter(nums)
        nums = sorted(nums)
        
        cands = []
        
        for num in nums:
            cands.append(num + k)
        for num in nums:
            cands.append(num - k)
        for num in nums:
            cands.append(num)
            
        res = 0
            
        
        
#         0 100 101 102 180 range=90
        
#         we must pick 90 to get all


        def findCount(gX, lteY, nums):
            leftIndex = bisect_right(nums, gX)
            rightIndex = bisect_right(nums, lteY) - 1
            return max(0, rightIndex - leftIndex + 1)

        def findCountInclusive(gteX, lY, nums):
            leftIndex = bisect_left(nums, gteX)
            rightIndex = bisect_left(nums, lY) - 1
            return max(0, rightIndex - leftIndex + 1)
        
        
        
        for num in cands:
            
            # find numbers < num that we can change into range
            lessThanChangeable = findCountInclusive(num - k, num, nums)
            moreThanChangeable = findCount(num, num + k, nums)
            
            allowedChange = min(numOperations, lessThanChangeable + moreThanChangeable)
            res = max(res, allowedChange + c[num])
            continue
        
        return res