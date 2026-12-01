class Solution:
    def maxDistinct(self, s: str) -> int:
        a = set([v for v in s])
        return len(a)