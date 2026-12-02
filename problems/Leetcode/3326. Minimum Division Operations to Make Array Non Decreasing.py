numToFacs = defaultdict(list)
N = 10**6 + 1

for fac in range(1, N):
    for multiple in range(2 * fac, N, fac):
        numToFacs[multiple].append(fac)
# print(numToFacs)

# hotfix since i misread greatest proper divisor
for key in numToFacs:
    numToFacs[key] = [max(numToFacs[key])]
        

class Solution:
    def minOperations(self, nums: List[int]) -> int:
        ans = 0
        right = nums[-1]
        for i in range(len(nums) - 2, -1, -1):
            # find biggest number we can make st <= right
            facs = numToFacs[nums[i]]
            l = 0
            r = len(facs) - 1
            res = None
            
            if nums[i] <= right:
                right = nums[i]
                continue
                
            while l<=r:
                m = (r + l) // 2
                factor = facs[m]
                divided = nums[i] // factor
                if divided <= right:
                    res = divided
                    r = m - 1
                else:
                    l = m + 1
            
            if res == None:
                return -1
            right = res
            ans += 1
        return ans
            
            
            
#         @cache
#         def dp(i, prev):
#             if i == len(nums):
#                 return 0
#             resHere = inf
#             ops = 0
#             curr = nums[i]
#             if curr >= prev:
#                 resHere = dp(i + 1, curr)
#             while not sieve.isPrime(curr):
#                 ops += 1
#                 curr = curr // numToBiggestDivisor[curr]
#                 resHere = min(resHere, 1 + dp(i + 1, curr))
#             return resHere
        
#         return dp(0, )
                
                