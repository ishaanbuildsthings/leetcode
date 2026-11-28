# Template by leetgoat_dot_dev (leetcode) ishaanbuildsthings (github)
# (_(
# /_/'_____/)
# "  |      |
#    |""""""|

# Note that this is derived from tin_le's CPP template he got from the yusapo question: https://judge.yosupo.jp/problem/static_range_mode_query
# I have an explanation on notion that I think should work but it works a little bit differently than this code. I don't fully understand the `occur` array here but I think I see another way to handle the "how many times does X appear in blocks L...R" in O(1) by doing an n root n preprocess on frequency counters for all starting blocks to all ending blocks. That should handle the same behavior as the occur array.

# ⚠️ No idea how constant-factor optimized this is, just pulled from tin_le and converted.
# ✅ Tested on online majority https://leetcode.com/problems/online-majority-element-in-subarray/submissions/1674467662/ passed in 2s

# Build             - O(n root n) time and space
# Query mode + frq  - O(rootN) time
import math

class RangeModeAndModeFrequency:
    """
    Online range-mode queries in O(sqrt(n)) time per query.
    Build: O(n * sqrt(n)), Memory: O(n * sqrt(n) + n)
    """
    def __init__(self, arr):
        self.arr = arr
        self.n = len(arr)
        # block size
        self.bk = int(math.sqrt(self.n)) or 1

        # 1) coordinate compress values
        vals = sorted(set(arr))
        self.V = vals  # list of unique values
        comp = {v: i for i, v in enumerate(vals)}
        self.U = len(vals)

        # 2) build compressed array A
        self.A = [comp[v] for v in arr]

        # 3) build occur and start arrays
        self.occur = [0] * self.n
        start = [0] * (self.U + 1)
        for i, a in enumerate(self.A):
            self.occur[i] = start[a]
            start[a] += 1
        # inclusive scan to get starting positions
        for i in range(1, self.U + 1):
            start[i] += start[i - 1]
        self.start = start

        # 4) build pos array
        self.pos = [0] * self.n
        for i in range(self.n - 1, -1, -1):
            a = self.A[i]
            start[a] -= 1
            self.pos[start[a]] = i

        # 5) precompute modeTable for each block span
        self.blocks = (self.n + self.bk - 1) // self.bk
        self.modeTable = [
            [(0, 0) for _ in range(self.blocks)]
            for _ in range(self.blocks)
        ]
        for bi in range(self.blocks):
            freq = [0] * self.U
            bestVal, bestCnt = 0, 0
            for bj in range(bi, self.blocks):
                lo = bj * self.bk
                hi = min(self.n, lo + self.bk)
                for k in range(lo, hi):
                    v = self.A[k]
                    freq[v] += 1
                    if freq[v] > bestCnt:
                        bestCnt = freq[v]
                        bestVal = v
                    elif freq[v] == bestCnt:
                        if v < bestVal:
                            bestVal = v
                self.modeTable[bi][bj] = (bestVal, bestCnt)

    def queryModeAndModeFrequency(self, left, right):
        """
        Return (modeValue, modeCount) for arr[left..right] inclusive.
        """
        if left > right:
            return None, 0

        r_excl = right + 1
        lb = 0 if left == 0 else (left - 1) // self.bk + 1
        rb = r_excl // self.bk

        # if no full blocks, brute force
        if lb >= rb:
            freq = {}
            bestVal, bestCnt = 0, 0
            for i in range(left, r_excl):
                a = self.A[i]
                freq[a] = freq.get(a, 0) + 1
                if freq[a] > bestCnt:
                    bestCnt = freq[a]
                    bestVal = a
                elif freq[a] == bestCnt:
                    if a < bestVal:
                        bestVal = a
            return self.V[bestVal], bestCnt

        # 1) middle full-block mode
        freqVal, freqCnt = self.modeTable[lb][rb - 1]

        # 2) patch left partial
        for i in range(left, lb * self.bk):
            a = self.A[i]
            j = self.occur[i] + self.start[a]
            if j + freqCnt - 1 < self.start[a + 1] and self.pos[j + freqCnt - 1] < r_excl and a < freqVal:
                freqVal = a
        
            while j + freqCnt < self.start[a + 1] and self.pos[j + freqCnt] < r_excl:
                freqCnt += 1
                freqVal = a

        # 3) patch right partial
        for i in range(rb * self.bk, r_excl):
            a = self.A[i]
            j = self.occur[i] + self.start[a]
            if j - freqCnt + 1 >= self.start[a] and self.pos[j - freqCnt + 1] >= left and a < freqVal:
                freqVal = a
        
            while j - freqCnt >= self.start[a] and self.pos[j - freqCnt] >= left:
                freqCnt += 1
                freqVal = a

        return self.V[freqVal], freqCnt


class Solution:
    def subarrayMajority(self, nums: List[int], queries: List[List[int]]) -> List[int]:
        x = RangeModeAndModeFrequency(nums)
        res = []
        for l, r, v in queries:
            mode, modeCt = x.queryModeAndModeFrequency(l, r)
            if modeCt >= v:
                res.append(mode)
            else:
                res.append(-1)
        return res
        