class Solution:
    def minZeroArray(self, nums: List[int], queries: List[List[int]]) -> int:
        l = 0
        r = 10**5 + 1
        
        resK = None
        
        def canDoInK(k):
            sweep = [0] * (len(nums) + 1)
            c = 0
            for x in range(min(k, len(queries))):
                l, r, v = queries[x]
                sweep[l] += v
                sweep[r + 1] -= v
            final = []
            for sweeped in sweep:
                c += sweeped
                final.append(c)
            
            return all(final[i] >= nums[i] for i in range(len(nums)))
        
        while l<=r:
            m = (r + l) // 2
            if canDoInK(m):
                resK = m
                r = m - 1
            else:
                l = m + 1
        
        if resK is None:
            return -1
        return resK
            
            

                