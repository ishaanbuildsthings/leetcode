class Solution:
    def minChanges(self, n: int, k: int) -> int:
        res = 0
        for offset in range(32, -1, -1):
            if (n >> offset & 1) and not (k >> offset & 1):
                res += 1
            if not (n >> offset & 1) and (k >> offset & 1):
                return -1
        return res