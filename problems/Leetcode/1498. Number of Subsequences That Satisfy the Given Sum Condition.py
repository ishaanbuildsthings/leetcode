pf = [1] # how many subsequences of length x
for i in range(1, 10**5):
    pf.append((2**i + pf[-1]) % (10**9 + 7))

def query(l, r):
    if l < 0:
        # weird edge cases to handle subsequences of length 1 and 2
        if r < 0:
            return 1
        return 1 + pf[r]
    if not l:
        return pf[r]
    return pf[r] - pf[l - 1]

class Solution:
    def numSubseq(self, nums: List[int], target: int) -> int:

        nums.sort()
        res = 0
        MOD = 10**9 + 7
        for i in range(len(nums)):
            if nums[i] > target:
                continue
            # assume this is the max

            # binary search for the biggest small
            l = 0
            r = i
            resI = None
            while l <= r:
                m = (r+l)//2
                num = nums[m]
                if num + nums[i] <= target:
                    resI = m
                    l = m + 1
                else:
                    r = m - 1
            if resI is None:
                continue

            shortestToggle = i - resI - 1
            longestToggle = i - 1
            totForThis = query(shortestToggle, longestToggle)
            res += totForThis
            res %= MOD
        
        return res % MOD
            
        
        # X, X+1, X+2, ...

        # 2^x +
