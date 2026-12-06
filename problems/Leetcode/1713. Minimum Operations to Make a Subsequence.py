def lengthOfLIS(nums: List[int]) -> int:
    dp = [] # dp[x] is the lowest ending number of a subsequence of length x+1
    for num in nums:
        # we want to find the longest subsequence where this is the new smallest
        l = 0
        r = len(dp) - 1
        resPos = inf
        while l <= r:
            m = (r + l) // 2
            dpNum = dp[m]
            # find the leftmost number we are <= to
            if num <= dpNum:
                resPos = min(resPos, m)
                r = m - 1
            else:
                l = m + 1
        if resPos == inf:
            dp.append(num)
        else:
            dp[resPos] = num
    return len(dp)

class Solution:
    def minOperations(self, target: List[int], arr: List[int]) -> int:
        targetSet = set(target)
        arr = [num for num in arr if num in targetSet]
        targetNumToMapped = {
            num : i for i, num in enumerate(target)
        }
        arr = [targetNumToMapped[num] for num in arr]
        lis = lengthOfLIS(arr)
        return len(target) - lis