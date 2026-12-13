# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/generic-seg-trees/GenericSparseTable.py

# e.g. int, str, tuple, ...
RawVal = int

# or can replace this Node type with an entire Node class and it works
Node = tuple


def baseFn(v: RawVal, i: int) -> Node:
    # return (v, v)
    pass


# combine MUST be idempotent: combine(x, x) == x (min, max, gcd, lcm, AND, OR, ... but NOT sum or count)
def combine(left: Node, right: Node) -> Node:
    # return (min(left[0], right[0]), max(left[1], right[1]))
    pass


# A static array (no updates): O(N log N) build, O(1) rangeQuery (one combine call), O(N log N) Nodes of memory
class SparseTable:
    def __init__(self, a, baseFn, combine):
        self.n = n = len(a)
        self.combine = combine
        # t[j][i]: the Node of a[i..i + 2^j - 1], for every i with i + 2^j <= n
        self.t = t = [[baseFn(v, i) for i, v in enumerate(a)]]
        j = 1
        while 2 * (1 << (j - 1)) <= n:
            prev, half = t[-1], 1 << (j - 1)
            t.append([combine(prev[i], prev[i + half]) for i in range(n - 2 * half + 1)])
            j += 1

    # how many elements
    def size(self):
        return self.n

    # the Node of a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError("pointGet: needs 0 <= i < n")
        return self.t[0][i]

    # the Node of a[l..r]: the combine of the two largest power-of-two blocks starting at l and ending at r (they
    # overlap, which is why combine must be idempotent); needs 0 <= l <= r < n, else IndexError
    def rangeQuery(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError("rangeQuery: needs 0 <= l <= r < n")
        j = (r - l + 1).bit_length() - 1
        row = self.t[j]
        if l + (1 << j) - 1 == r:
            return row[l]
        return self.combine(row[l], row[r - (1 << j) + 1])

    # the Node of the whole array; needs n >= 1, else IndexError
    def rangeQueryAll(self):
        if self.n == 0:
            raise IndexError("rangeQueryAll: needs n >= 1")
        return self.rangeQuery(0, self.n - 1)


class Solution:
    def balancedSplits(self, s: str, queries: list[str]) -> list[int]:
        # s = 'aabbc'
        # queries = ['ab']
        # queries = ["ac","ab","cc","dz"]


        
        def toMask(c):
            return (1 << (ord(c) - ord('a')))

        masks = [toMask(x) for x in s]

        # print(masks)

        sparse = SparseTable(masks, lambda x, i : x, lambda x, y : x | y)

        fmask = (1 << 26) - 1


        res = []
        for q in queries:
            l = 0
            r = len(s) - 1
            resI = -1

            maskValid = 0
            ol = ord(q[0]) - ord('a')
            oh = ord(q[1]) - ord('a')
            for oid in range(ol, oh + 1):
                maskValid |= (1 << oid)



            # print(bin(maskValid)[2:])
            # print(q)
            # print('---')
            # find leftmost
            while l <= r:
                m = (l + r) // 2
                # m = 1
                # print(f'{m=}')
                ql = sparse.rangeQuery(0, m)
                maskLeft = (ql & maskValid).bit_count()

                if m + 1 < len(s):
                    
                    qr = sparse.rangeQuery(m + 1, len(s) - 1)
                    # print('valid')
                else:
                    qr = 0

                # print(f'm: {m}')
                
                maskRight = (qr & maskValid).bit_count()

                # print(f'left cnt: {maskLeft} right cnt: {maskRight}')

                
                if maskLeft == maskRight:
                    resI = m
                    r = m - 1
                elif maskLeft > maskRight:
                    r = m - 1
                else:
                    l = m + 1
                

                # return

            res.append(resI)

        return res
            
                
        