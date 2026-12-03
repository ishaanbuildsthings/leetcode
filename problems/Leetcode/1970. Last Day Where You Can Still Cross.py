class Solution:
    def latestDayToCross(self, row: int, col: int, cells: List[List[int]]) -> int:
        height = row
        width = col

        cellToTime = { tuple([cell[0] - 1, cell[1] - 1]) : i + 1 for i, cell in enumerate(cells) }

        def canReach(time):
            q = collections.deque()
            for column in range(width):
                if (0, column) not in cellToTime or cellToTime[(0, column)] > time:
                    q.append((0, column))
            seen = set(tup for tup in q)
            DIFFS = [ [1, 0], [-1, 0], [0, 1], [0, -1] ]
            while q:
                length = len(q)
                for _ in range(length):
                    r, c = q.popleft()
                    for rowDiff, colDiff in DIFFS:
                        newRow, newCol = r + rowDiff, c + colDiff
                        # skip out of bounds
                        if newRow < 0 or newRow == height or newCol < 0 or newCol == width:
                            continue
                        # skip seen
                        if (newRow, newCol) in seen:
                            continue
                        # skip water
                        if (newRow, newCol) in cellToTime and cellToTime[(newRow, newCol)] <= time:
                            continue
                        if newRow == height - 1:
                            return True
                        seen.add((newRow, newCol))
                        q.append((newRow, newCol))
            
            return False
        

        l = 0
        r = height * width
        while l < r:
            m = math.ceil((r + l) / 2)
            if canReach(m):
                l = m
            else:
                r = m - 1
        return l if canReach(l) else l - 1




