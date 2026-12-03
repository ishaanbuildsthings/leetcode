class Solution:
    def constructProductMatrix(self, mat: List[List[int]]) -> List[List[int]]:
        MOD = 12345
        primes = [3, 5, 823] # 12345 = 3 * 5 * 823

        HEIGHT = len(mat)
        WIDTH = len(mat[0])


        cells = []
        totalExp = [0, 0, 0]
        totalCoprime = 1

        for r in range(HEIGHT):
            for c in range(WIDTH):
                v = mat[r][c]
                exps = []
                for k, p in enumerate(primes):
                    e = 0
                    while v % p == 0:
                        v //= p
                        e += 1
                    exps.append(e)
                    totalExp[k] += e
                rem = v % MOD
                cells.append((exps, rem))
                totalCoprime = totalCoprime * rem % MOD

        res = [[0] * WIDTH for _ in range(HEIGHT)]
        idx = 0
        for r in range(HEIGHT):
            for c in range(WIDTH):
                exps, rem = cells[idx]
                idx += 1
                val = totalCoprime * pow(rem, -1, MOD) % MOD
                for k, p in enumerate(primes):
                    val = val * pow(p, totalExp[k] - exps[k], MOD) % MOD
                res[r][c] = val

        return res