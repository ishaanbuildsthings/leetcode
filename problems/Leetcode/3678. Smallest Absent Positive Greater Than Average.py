class Solution:
    def smallestAbsent(self, nums: List[int]) -> int:
        avg = sum(nums) / len(nums)
        c = Counter(nums)
        print(avg)
        for number in range(1, 200):
            if (number > avg) and not c[number]:
                return number
        