class Solution:
    def firstUniqueFreq(self, nums: List[int]) -> int:
        c = Counter(nums)
        frqs = Counter()
        for k, v in c.items():
            frqs[v] += 1
        for v in nums:
            frq = c[v]
            if frqs[frq] == 1:
                return v
        return -1