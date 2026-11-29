class Solution:
    def findMirrorException(self, nums: list[int]) -> int:
        res = None
        for v in nums:
            s = str(v)
            s2 = s[::-1]
            if int(s2) not in nums:
                return v
        return -1