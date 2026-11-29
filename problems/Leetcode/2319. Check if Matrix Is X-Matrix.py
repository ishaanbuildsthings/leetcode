class Solution:
    def checkXMatrix(self, grid: List[List[int]]) -> bool:
        return all(
            grid[r][c] if (r == c or r == len(grid) - c - 1) else 
            not grid[r][c]
            for r in range(len(grid)) 
            for c in range(len(grid))
        )