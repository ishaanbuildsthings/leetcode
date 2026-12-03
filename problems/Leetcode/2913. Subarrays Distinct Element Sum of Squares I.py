class Solution:
    def sumCounts(self, nums: List[int]) -> int:
        res = 0
        for l in range(len(nums)):
            seen = set()
            for r in range(l, len(nums)):
                seen.add(nums[r])
                res += (len(seen)**2)
        return res
                