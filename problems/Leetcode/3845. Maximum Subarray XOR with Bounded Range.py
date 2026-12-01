# MIN sparse table
# O(n log n) build
# O(1) range MIN

class SparseMin:
    def __init__(self, arr):
        self.n = len(arr)
        self.LOG = self.n.bit_length()
        self.sparse = [[0] * self.n for _ in range(self.LOG)]
        for i in range(self.n):
            self.sparse[0][i] = arr[i]
        for power in range(1, self.LOG):
            halfWidth = 1 << (power - 1)
            for left in range(self.n):
                val = self.sparse[power - 1][left]
                rightEdge = left + halfWidth
                if rightEdge < self.n:
                    val = min(val, self.sparse[power - 1][rightEdge])
                self.sparse[power][left] = val

    def query(self, l, r):
        width = r - l + 1
        maxPow = width.bit_length() - 1
        powWidth = 1 << maxPow
        return min(
            self.sparse[maxPow][l],
            self.sparse[maxPow][l + width - powWidth]
        )

# MAX sparse table
# O(n log n) build
# O(1) range MAX

class SparseMax:
    def __init__(self, arr):
        self.n = len(arr)
        self.LOG = self.n.bit_length()
        self.sparse = [[0] * self.n for _ in range(self.LOG)]
        for i in range(self.n):
            self.sparse[0][i] = arr[i]
        for power in range(1, self.LOG):
            halfWidth = 1 << (power - 1)
            for left in range(self.n):
                val = self.sparse[power - 1][left]
                rightEdge = left + halfWidth
                if rightEdge < self.n:
                    val = max(val, self.sparse[power - 1][rightEdge])
                self.sparse[power][left] = val

    def query(self, l, r):
        width = r - l + 1
        maxPow = width.bit_length() - 1
        powWidth = 1 << maxPow
        return max(
            self.sparse[maxPow][l],
            self.sparse[maxPow][l + width - powWidth]
        )

class XorTrie:
    def __init__(self, maxBit=29):
        self.maxBit = maxBit
        self.trie = [None, None, 0]  # [child0, child1, count]

    def add(self, num):
        node = self.trie
        for i in range(self.maxBit, -1, -1):
            bit = (num >> i) & 1
            if node[bit] is None:
                node[bit] = [None, None, 0]
            node = node[bit]
            node[2] += 1

    def remove(self, num):
        node = self.trie
        for i in range(self.maxBit, -1, -1):
            bit = (num >> i) & 1
            node = node[bit]
            node[2] -= 1

    def maxXorAgainstX(self, x):
        node = self.trie
        result = 0
        for i in range(self.maxBit, -1, -1):
            bit = (x >> i) & 1
            want = 1 - bit
            if node[want] and node[want][2] > 0:
                result |= (1 << i)
                node = node[want]
            else:
                node = node[bit]
        return result

class Solution:
    def maxXor(self, nums: list[int], k: int) -> int:
        mx = SparseMax(nums)
        mn = SparseMin(nums)
        trie = XorTrie(20)
        # trie.add(0)
        res = 0
        small = inf
        big = -inf
        pfs = []
        curr = 0
        for v in nums:
            curr ^= v
            pfs.append(curr)
            big = max(big, v)
            small = min(small, v)
            if big - small <= k:
                res = max(res, curr)
        

        # 0 1 2 3 4 5 6 7 8 9 10
        
        #     -
        #     ---
        #     -----
        #     -------
        #     ---------

        terms = Counter()



        # slide while we can
        # once we break the k difference invariant drop from left, but evertyhing in our pool is now XORd by what we dropped out
        # so to find the max xor in our pool we need the max XOR value when XORd against something


        res = max(res, max(nums))
        l = r = 0
        n = len(nums)
        outsideXor = 0
        pfXor = 0
        added = False
        size = 0
        while r < len(nums):
            # print('=========')
            # print(f'{r=} starting {l=}')
            gain = nums[r]
            pfXor ^= gain
            # print(f'{pfXor=}')
            while mx.query(l, r) - mn.query(l, r) > k:
                lost = nums[l]
                lostPf = pfs[l]
                trie.remove(lostPf)
                # print(f'lost pf: {lostPf}')
                terms[lostPf] -= 1
                size -= 1
                outsideXor ^= lost
                l += 1
            #     print(f'incremented an l now: {l=}')
            # print(f'{outsideXor=}')
            # print(f'{l=} {r=}')

            trie.add(pfXor)
            terms[pfXor] += 1
            size += 1
            added = True
            if added and size > 0:
                res = max(res, trie.maxXorAgainstX(outsideXor))
                # print(f'res now: {res}')
            # print(f'range now: {l=} {r=}')
            # print(f'outside xor: {outsideXor}')
            # print(f'{terms=}')
            res = max(res, trie.maxXorAgainstX(pfXor))
            # print(f'{res=}')
            r += 1

        return res


        # 5 1 4 2 (prefix xors)

        # we only hold _ _ 4 2 now
        # but outside xor that got dropped is 1
        # so really 5 and 3
            
            
            