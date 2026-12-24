class Solution:
    def countCornerRectangles(self, grid: List[List[int]]) -> int:
        res = 0
        height = len(grid)
        width = len(grid[0])
        pairs = Counter() # maps (i, j) to a count of pairs that have occured

        # could optimize by rotating the matrix if n<m or something
        for r in range(height):
            for i in range(width - 1):
                for j in range(i + 1, width):
                    if grid[r][i] and grid[r][j]:
                        res += pairs[(i, j)]
                        pairs[(i, j)] += 1
        return res
