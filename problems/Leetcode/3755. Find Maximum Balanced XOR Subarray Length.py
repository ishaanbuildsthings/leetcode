class Solution:
    def maxBalancedSubarray(self, nums: List[int]) -> int:
        mp = {} # maps (xor, evenSurplus) -> earliest index
        mp[(0,0)] = -1
        currXor = 0
        currEvens = 0
        currOdds = 0
        res = 0
        for i in range(len(nums)):
            currXor ^= nums[i]
            currEvens += nums[i] % 2 == 0
            currOdds += nums[i] % 2 == 1
            reqXor = currXor
            currEvenSurplus = currEvens - currOdds
            reqRemoveEvens = -1 * currEvenSurplus
            if (reqXor, currEvenSurplus) in mp:
                early = mp[(reqXor, currEvenSurplus)]
                length = i - early
                res = max(res, length)
            else:
                mp[(currXor, currEvenSurplus)] = i

        return res
                
            