def matrixExponentiate(mat, power, mod):
    size = len(mat)
    result = [[1 if i == j else 0 for j in range(size)] for i in range(size)]
    
    def matrixMultiply(a, b):
        return [[sum(a[i][k] * b[k][j] for k in range(size)) % mod for j in range(size)] for i in range(size)]
    
    while power > 0:
        if power % 2 == 1:
            result = matrixMultiply(result, mat)
        mat = matrixMultiply(mat, mat)
        power //= 2
    return result

def matrixVectorMultiply(mat, vec, mod):
    size = len(mat)
    return [sum(mat[i][j] * vec[j] for j in range(size)) % mod for i in range(size)]

class Solution:
    def lengthAfterTransformations(self, s: str, t: int, nums: List[int]) -> int:
        # tells us if letter X produces letter Y
        def doesProduce(x, y):
            if x == y:
                return False
            xMade = nums[x]
            if y < x:
                y += 26
            return x + xMade >= y
            
        mat = [[0] * 26 for _ in range(26)]
        for r in range(26):
            for c in range(26):
                if doesProduce(c, r):
                    mat[r][c] = 1
        
        matPowed = matrixExponentiate(mat, t, 10**9 + 7)

        c = Counter(s)
        ABC = 'abcdefghijklmnopqrstuvwxyz'
        vec = [c[key] for key in ABC]

        finalMat = matrixVectorMultiply(matPowed, vec, 10**9+7)
        return sum(finalMat) % (10**9+7)


        # mat[r][c] means if the cth letter produces the rth letter
        # so like
        # [[0, 1, 0],
        #  [0, 0, 1],
        #  [1, 1, 1]]
        # means that a `b` produces an `a` given the first row

