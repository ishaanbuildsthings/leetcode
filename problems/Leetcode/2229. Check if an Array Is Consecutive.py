class Solution:
    def isConsecutive(self, nums: List[int]) -> bool:
        numSet = set(nums)
        minNum = min(nums)
        return all(
            num in numSet for num in range(minNum, minNum + len(nums))
        )