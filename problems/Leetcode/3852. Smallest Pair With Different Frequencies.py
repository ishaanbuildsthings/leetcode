class Solution:
    def minDistinctFreqPair(self, nums: list[int]) -> list[int]:
        c = Counter(nums)
        allNums = set(nums)
        v = c.values()
        if min(v) == max(v):
            return [-1, -1]
        small = min(nums)
        nums.sort()
        for num in nums:
            if num > small and c[num] != c[small]:
                return [small, num]