pals = []
for number in range(100_000):
    b = bin(number)[2:]
    if b == b[::-1]:
        pals.append(number)

def closest(nums, target):
    l = 0
    r = len(nums) - 1
    while l <= r:
        m = (l + r) // 2
        if nums[m] == target:
            return nums[m]
        if nums[m] < target:
            l = m + 1
        else:
            r = m - 1
    if r < 0:
        return nums[0]
    if l >= len(nums):
        return nums[-1]
    return nums[l] if abs(nums[l] - target) < abs(nums[r] - target) else nums[r]


class Solution:
    def minOperations(self, nums: List[int]) -> List[int]:
        res = []
        for v in nums:
            x = closest(pals, v)
            res.append(abs(x-v))
        return res
            
        