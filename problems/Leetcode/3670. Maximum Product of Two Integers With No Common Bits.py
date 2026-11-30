class Solution:
    def maxProduct(self, arr: List[int]) -> int:
        arr.sort()

        # before inserting a # into the trie, find the smallest XOR of this against a # in the trie
        # if 0, we can use this

        # 5 * 6 vs 1 * 100


        # 

        # need to query largest # that is a submask of the inverse of X for all X

        mx = max(arr)
        bits = mx.bit_length() if mx > 0 else 1
        full = (1 << bits) - 1
        sz = 1 << bits
        best = [-1] * sz
        for x in arr:
            best[x] = x
            # if x > best[x]:
            #     best[x] = x
        for b in range(bits):
            mask = 1 << b
            for mask2 in range(sz):
                if mask2 & mask:
                    prev = mask2 ^ mask
                    if best[prev] > best[mask2]:
                        best[mask2] = best[prev]

        # gets largest # that is a submask of mask
        def queryMx(mask):
            return best[mask & ((1 << bits) - 1)]

        res = 0
        for i, v in enumerate(arr):
            inv = full ^ v
            res = max(res, queryMx(inv) * v)

        return res
        