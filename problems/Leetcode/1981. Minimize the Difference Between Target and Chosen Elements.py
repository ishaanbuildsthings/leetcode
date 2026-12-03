# Solution 1, dp with pruning or with binary search
# class Solution:
#     def minimizeTheDifference(self, mat: List[List[int]], target: int) -> int:
#         HEIGHT = len(mat)
#         for i in range(len(mat)):
#             mat[i] = sorted(set(mat[i]))

#         @cache
#         def dp(rowNum, prevSum):
#             # base case
#             if rowNum == HEIGHT:
#                 return abs(prevSum - target)
            
#             resForThis = float('inf')
#             prevResult = None
#             for num in mat[rowNum]:
#                 ifTakeThis = dp(rowNum + 1, prevSum + num)
#                 resForThis = min(resForThis, ifTakeThis)
#                 # a bit of pruning, could even use binary search to find the peak element
#                 if prevResult != None and ifTakeThis > prevResult:
#                     break
#                 prevResult = ifTakeThis
            
#             return resForThis
        
#         return dp(0, 0)

# Solution 2, bitset

class Solution:
    def minimizeTheDifference(self, mat: List[List[int]], target: int) -> int:
        biggestSum = 0 # extra pruning by reducing ending iterations
        for i in range(len(mat)):
            biggestSum += max(mat[i])
            mat[i] = list(set(mat[i])) # extra pruning
            
        doableSums = 1 # initially only 0 is doable
        for row in mat:
            newMask = 0
            for num in row:
                withThisNumber = doableSums << num
                newMask |= withThisNumber
            doableSums = newMask
        res = float('inf')
        
        # could start at target and iterate out the left and right
        for offset in range(biggestSum + 1):
            if doableSums >> offset & 1:
                res = min(res, abs(offset - target))
        return res
                