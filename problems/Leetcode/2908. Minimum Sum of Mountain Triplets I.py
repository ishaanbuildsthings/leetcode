class Solution:
    def minimumSum(self, nums: List[int]) -> int:
        prefixSmallest = []
        runningSmallest = float('inf')
        for i in range(len(nums)):
            runningSmallest = min(runningSmallest, nums[i])
            prefixSmallest.append(runningSmallest)
        
        postfixSmallest = [None for _ in range(len(nums))]
        runningSmallest = float('inf')
        for i in range(len(nums) - 1, -1, -1):
            runningSmallest = min(runningSmallest, nums[i])
            postfixSmallest[i] = runningSmallest
        
        res = float('inf')
        # print(f'prefix: {prefixSmallest}')
        # print(f'postfix: {postfixSmallest}')
        
        for i in range(1, len(nums) - 1):
            # print(f'i is {i}')
            smallestLeft = prefixSmallest[i - 1]
            smallestRight = postfixSmallest[i + 1]
            # print(f'small left: {smallestLeft} smallRight: {smallestRight}')
            if smallestLeft < nums[i] and smallestRight < nums[i]:
                total = nums[i] + smallestLeft + smallestRight
                res = min(res, total)
        
        return res if res != float('inf') else -1