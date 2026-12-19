class Solution:
    def countSubarrays(self, nums: list[int]) -> int:
        vtoi = defaultdict(list)
        for i,v in enumerate(nums):
            vtoi[v].append(i)
        res = 0
        for k, buck in vtoi.items():
            res += len(buck)-1
        return res