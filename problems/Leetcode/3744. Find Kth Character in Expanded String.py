class Solution:
    def kthCharacter(self, s: str, k: int) -> str:
        curr = 0
        streak = 1
        for i, v in enumerate(s):
            if v == ' ':
                curr += 1
                streak = 1
            else:
                curr += streak
                streak += 1
            if curr > k:
                return v
        return s[-1]
            