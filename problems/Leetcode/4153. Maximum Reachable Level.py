class Solution:
    def maxLevel(self, x: int, fastRate: int, slowRate: int, t: int) -> int:
        level = x
        while t > 0:
            time = fastRate if level < 70 else slowRate
            if time > t:
                break
            t -= time
            level += 1
        return min(100, level)