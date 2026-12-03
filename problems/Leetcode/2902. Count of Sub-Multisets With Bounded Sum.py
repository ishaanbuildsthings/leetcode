MOD = 10**9 + 7

class Solution:
    def countSubMultisets(self, nums, l, r):
        c = Counter(nums)
        nums = [x for x in nums if x] # remove 0s, as looping with them causes issues
        uniq = sorted(set(nums))
        

        dp = [0] * (r + 1) # number of way to make a certain sum
        dp[0] = 1

        for i, v in enumerate(uniq):

            # strided sum, so stride[i] is dp[i] + dp[i-v] + ... until 0
            stride = dp[:]
            for j in range(v, r + 1):
                stride[j] += stride[j - v]
                stride[j] %= MOD

            ndp = [0] * (r + 1)
            ndp[0] = 1

            # sum of dp[top] + dp[top-v] + ... + dp[top - copies*v]
            def sumQuery(top, copies):
                onRight = stride[top]
                cut = top - (copies + 1) * v
                lost = stride[cut] if cut >= 0 else 0
                return (onRight - lost) % MOD

            mxCopies = c[v]
            for nsum in range(r + 1):

                # we could add 0 copies of v, 1 copy, 2 copies, ...
                mostCopiesWeCanLose = min(mxCopies, nsum // v)
                ndp[nsum] = sumQuery(nsum, mostCopiesWeCanLose)
            
            dp = ndp
        
        return (sum(dp[l:r + 1]) * (c[0] + 1)) % MOD