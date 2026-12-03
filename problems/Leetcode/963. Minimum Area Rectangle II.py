class Solution:
    def minAreaFreeRect(self, points: list[list[int]]) -> float:
        mp = defaultdict(list) # maps (midpoint, length) -> list of points with it

        def getMidpoint(p1, p2):
            x1, y1 = p1
            x2, y2 = p2
            dx = abs(x1 - x2) / 2
            nx = min(x1, x2) + dx
            dy = abs(y1 - y2) / 2
            ny = min(y1, y2) + dy
            return nx, ny
        
        def getDist(p1, p2):
            x1, y1 = p1
            x2, y2 = p2
            dx = abs(x1 - x2)
            dy = abs(y1 - y2)
            return sqrt(dx**2 + dy**2)
        
        res = inf
        
        for i in range(len(points)):
            for j in range(i + 1, len(points)):
                mid = getMidpoint(points[i], points[j])
                dist = getDist(points[i], points[j])
                key = (mid, dist)
                for prevPoint1, prevPoint2 in mp[key]:
                    side1 = getDist(points[i], prevPoint1)
                    side2 = getDist(points[i], prevPoint2)
                    area = side1 * side2
                    res = min(res, area)
                mp[key].append((points[i], points[j]))
        
        return res if res != inf else 0

