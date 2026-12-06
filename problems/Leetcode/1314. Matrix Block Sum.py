class RangeSumQuery2d:
    def __init__(self, matrix):
        self.matrix = matrix
        self.prefixSums = [[0 for _ in range(len(matrix[0]))] for _ in range(len(matrix))]
        for r in range(len(matrix)):
            for c in range(len(matrix[0])):
                sumForCell = 0
                if r > 0:
                    sumForCell += self.prefixSums[r - 1][c]
                if c > 0:
                    sumForCell += self.prefixSums[r][c - 1]
                sumForCell += matrix[r][c]
                if r > 0 and c > 0:
                    sumForCell -= self.prefixSums[r-1][c-1]
                self.prefixSums[r][c] = sumForCell

    def sumRegion(self, row1, col1, row2, col2):
        sumForRegion = 0
        sumForRegion += self.prefixSums[row2][col2]
        if row1 > 0 and col1 > 0:
            sumForRegion += self.prefixSums[row1 - 1][col1 - 1]
        if col1 > 0:
            sumForRegion -= self.prefixSums[row2][col1 - 1]
        if row1 > 0:
            sumForRegion -= self.prefixSums[row1 - 1][col2]
        return sumForRegion



class Solution:
    def matrixBlockSum(self, mat: List[List[int]], k: int) -> List[List[int]]:
        rsq = RangeSumQuery2d(mat)
        height = len(mat)
        width = len(mat[0])
        res = [[None] * width for _ in range(height)]
        for r in range(height):
            for c in range(width):
                top = max(0, r - k)
                bot = min(height - 1, r + k)
                left = max(0, c - k)
                right = min(width - 1, c + k)
                res[r][c] = rsq.sumRegion(top, left, bot, right)
        return res