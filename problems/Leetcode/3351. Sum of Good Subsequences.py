class Solution:
    def sumOfGoodSubsequences(self, nums: List[int]) -> int:
        n = len(nums)
        ends = [0] * (max(nums) + 1) # how many subsequences end with x, for ...i as we go, where we must take the `ith`
        # print(ends)
        
        endSaved = [None] * len(nums) # maps an i to how many subsequences end with nums[i] for ...i, where we must take the `ith`
        M = 10**9 + 7
        
        for i in range(len(nums)):
            # print(f'iter on i={i}')
            down = nums[i] - 1
            up = nums[i] + 1
            # print('up down', up, down)
            newWays = 0
            if down >= 0:
                newWays += ends[down]
            if up < len(ends):
                newWays += ends[up]
            # print(f'new ways from prior constructions: {newWays}')
            finalWays = newWays + 1
            # print(f'final ways: {finalWays}')
            endSaved[i] = finalWays % M
            actualFinal = finalWays + ends[nums[i]]
            ends[nums[i]] = actualFinal % M
            # print(f'ends now: {ends}')
        
        # print(endSaved)
        
        starts = [0] * (max(nums) + 1) # how many subsequences start with X, for i... as we go backwards, DONT NEED TO TAKE ITH
        
        startsSaved = [None] * len(nums) # maps an i to how many subsequences start with nums[i] for i..., where we must take the `ith`
        
        for i in range(len(nums) - 1, -1, -1):
            up = nums[i] + 1
            down = nums[i] - 1
            newWays = 0
            if down >= 0:
                newWays += starts[down]
            if up < len(starts):
                newWays += starts[up]
            finalWays = newWays + 1
            startsSaved[i] = finalWays % M
            actualFinal = finalWays + starts[nums[i]]
            starts[nums[i]] = actualFinal % M
        
        res = 0
        
        for i in range(len(nums)):
            res += startsSaved[i] * endSaved[i] * nums[i]
            res %= (10**9 + 7)
        
        return res % (10**9 + 7)
                
            