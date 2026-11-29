# class Solution:
#     def countPairs(self, nums: List[int], k: int) -> int:
#         c = Counter(nums)
#         res = 0
#         for num in c:
#             if num**2 % k == 0:
#                 res += c[num] * (c[num]+1) / 2
#         return int(res)

class Solution:
    def countPairs(self, nums: List[int], k: int) -> int:
        n = len(nums)
        res = 0  # number of pairs meeting the requirements
        for i in range(n - 1):
            for j in range(i + 1, n):
                if (i * j) % k == 0 and nums[i] == nums[j]:
                    res += 1
        return res