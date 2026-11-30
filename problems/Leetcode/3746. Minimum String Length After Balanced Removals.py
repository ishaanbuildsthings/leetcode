class Solution:
    def minLengthAfterRemovals(self, s: str) -> int:
        a = sum(x == 'a' for x in s)
        b = len(s) - a
        return max(a, b) - min(a, b)