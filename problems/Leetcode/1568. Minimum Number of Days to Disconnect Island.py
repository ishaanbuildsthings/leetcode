class Solution:
    def minDays(self, grid: List[List[int]]) -> int:
        height = len(grid)
        width = len(grid[0])

        # count islands

        def countIslands(grid):
            seen = set()

            def mark(r, c):
                t = (r, c)
                seen.add(t)
                for rDiff, cDiff in [[1,0],[-1,0],[0,1],[0,-1]]:
                    newRow = r + rDiff
                    newCol = c + cDiff
                    if newRow >= 0 and newRow < height and newCol >= 0 and newCol < width and grid[newRow][newCol] and not (newRow, newCol) in seen:
                        mark(newRow, newCol)
            
            islands = 0
            for r in range(height):
                for c in range(width):
                    if grid[r][c] and not (r, c) in seen:
                        islands += 1
                        mark(r, c)
            
            return islands
        
        islands = countIslands(grid)

        if islands != 1:
            return 0
        
        # check strong connection

        for r in range(height):
            for c in range(width):
                if not grid[r][c]:
                    continue
                newGrid = [row[:] for row in grid]
                newGrid[r][c] = 0
                islands = countIslands(newGrid)
                if islands != 1:
                    return 1
        
        return 2

    # 1 0 0
    # 1 1 0
    # 1 0 0
            