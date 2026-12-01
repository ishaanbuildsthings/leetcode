class Solution:
    def centeredSubarrays(self, nums: List[int]) -> int:
        res = 0
        for l in range(len(nums)):
            tot = 0
            c = Counter()
            for r in range(l, len(nums)):
                tot += nums[r]
                c[nums[r]] += 1
                if c[tot]:
                    res += 1

        return res