class Solution:
    def maxFrequency(self, nums: List[int], k: int, numOperations: int) -> int:
        c = Counter(nums)
        nums = sorted(nums)
        # print(f'nums={nums}')
        res = 0
        
        big = max(nums)
        
        
        def findCount(gX, lteY, nums):
            leftIndex = bisect_right(nums, gX)
            rightIndex = bisect_right(nums, lteY) - 1
            return max(0, rightIndex - leftIndex + 1)

        def findCountInclusive(gteX, lY, nums):
            leftIndex = bisect_left(nums, gteX)
            rightIndex = bisect_left(nums, lY) - 1
            return max(0, rightIndex - leftIndex + 1)
        
        
        
        # change all to the ith number
        for num in range(1, big + 1):
            
            # find numbers < num that we can change into range
            lessThanChangeable = findCountInclusive(num - k, num, nums)
            moreThanChangeable = findCount(num, num + k, nums)
            
            allowedChange = min(numOperations, lessThanChangeable + moreThanChangeable)
            res = max(res, allowedChange + c[num])
            continue
        
        return res
            
            
            
#             print(f'num={num}')
#             # fin the leftmost number, < num, where that number is >= num-k
#             # left = 0
#             # right = len(nums) - 1
#             changeable = 0
            
#             insertIdx = bisect.bisect_left(nums, num)
#             print(f'insert idx: {insertIdx}')
            
#             leftmostIdx = findLeftmost(nums, num, num - k)
# #             # print(f'init changeable: {changeable}')
# #             resHere = None
# #             while left <= right:
# #                 m = (left + right) // 2
# #                 leftNum = nums[m]
# #                 if leftNum >= num - k:
# #                     resHere = m
# #                     right = m - 1
# #                 else:
# #                     left = m + 1
            
# #             changeable += i - resHere # dont include current

#             rightmostIdx = findRightmost(nums, num, num + k)
    
#             print(f'leftmostIdx: {leftmostIdx}, rightmostIdx: {rightmostIdx}')
        
#             leftReach = (insertIdx - leftmostIdx) if leftmostIdx != -1 else 0
#             rightReach = (rightmostIdx - insertIdx) if rightmostIdx != -1 else 0
            
#             print(f'left reach: {leftReach}')
#             print(f'right reach: {rightReach}')
            
            
#             # find rightmost >= i where that number is <= num+k
# #             left = i
# #             right = len(nums) - 1
# #             resHere = None
# #             while left <= right:
# #                 m = (left+right)//2
# #                 rightNum = nums[m]
# #                 if rightNum <= num + k:
# #                     resHere = m
# #                     left = m + 1
# #                 else:
# #                     right = m - 1
            
# #             changeable += resHere - i
# #             changeable = min(changeable, numOperations)
# #             changeable += c[num]
            
#             res = max(res, changeable)
        
        # return res
                
                
                    
            
        