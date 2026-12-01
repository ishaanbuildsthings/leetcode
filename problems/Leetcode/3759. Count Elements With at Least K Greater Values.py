class Solution:
    def countElements(self, nums: List[int], k: int) -> int:
        nums.sort()
        r = defaultdict(lambda: -1)
        for i, v in enumerate(nums):
            r[v] = i

        res = 0
        for num in nums:
            gt = len(nums) - r[num] - 1
            res += gt >= k
        return res