class Solution:
    def countHillValley(self, nums: List[int]) -> int:
        # can prob do O(1) space
        dupe = []
        for num in nums:
            if dupe and dupe[-1] != num:
                dupe.append(num)
            elif not dupe:
                dupe.append(num)
        return sum(
            (
                dupe[i] > (dupe[i - 1]) and
                dupe[i] > (dupe[i + 1])
            )
                  or
            (
                dupe[i] < (dupe[i - 1]) and
                dupe[i] < (dupe[i + 1])
            )
            for i in range(1, len(dupe) - 1)
        )