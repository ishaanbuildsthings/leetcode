class Solution:
    def visiblePoints(self, points: List[List[int]], angle: int, location: List[int]) -> int:
        origLength = len(points)
        points = [p for p in points if p != location]
        copies = origLength - len(points)

        def angleFromEast(point, loc):
            return (math.degrees(math.atan2(point[1] - loc[1], point[0] - loc[0])) + 360) % 360

        angles = sorted([angleFromEast(p, location) for p in points])
        angles += [a + 360 for a in angles]
        
        res = 0
        l = r = 0
        while r < len(angles):
            newAngle = angles[r]
            while newAngle - angles[l] > angle:
                l += 1
            res = max(res, r - l + 1)
            r += 1
        
        return res + copies
