# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/suffix-array-lcp-sparse-table/template.py
# @operations: getAll isLexicographicallyGreater longestCommonPrefix pointGet rangesEqual size
# @data-structure-type: suffix-array
# @letters: same
# @complexities:
#   getAll: N
#   isLexicographicallyGreater: 1
#   longestCommonPrefix: 1
#   pointGet: 1
#   rangesEqual: 1
#   size: 1
#   build: N*log(N)
# @memory:
#   layout: none
#   node: sa[1*N] rank[1*N] lcp[1*N] table[1*N*log(N)]
#   tags: none
#   other: arr[1*N]
#   note: the suffix array by prefix doubling (each round a counting sort, O(N), at most log N rounds), Kasai's LCP array between neighbouring suffixes, and a sparse table of LCP minimums, so the common prefix of any two suffixes is one range min; nothing is hashed, so every answer is exact

# Suffix array of a static array or string, for comparing any two ranges: are they equal, how long is their common
# prefix, which is lexicographically bigger, each O(1) and exact (no hashing, so no collisions to worry about). Built
# once in O(N log N); no updates. Values are numbers (any size, negatives included) or single characters: they are
# only compared with each other. All indices 0-based, ranges inclusive.
# Also there to read: sa[k] = the start of the k-th smallest suffix, rank[i] = where the suffix starting at i sits in
# sa, lcp[k] = the common prefix length of the suffixes at sa[k-1] and sa[k] (lcp[0] = 0).
#
# Usage:
#     sa = SuffixArray("banana")                 # a string (values are its characters)
#     nums = SuffixArray([3, 1, 4, 1, 5])        # or a list of numbers
#     sa.isLexicographicallyGreater(0, 2, 1, 3)  # 1: "ban" > "ana" (-1 if smaller, 0 if equal)
#     sa.isLexicographicallyGreater(1, 2, 1, 3)  # -1: "an" is a proper prefix of "ana", so smaller
#     sa.longestCommonPrefix(1, 3)               # 3: "anana" and "ana" share "ana"
#     sa.rangesEqual(1, 3, 3, 5)                 # True: "ana" == "ana"


class SuffixArray:
    # O(N log N) -- arrOrString: the array (a list of ints, any size, negatives included) or a string / list of single
    # characters (non-empty)
    def __init__(self, arrOrString):
        arr = self.arr = list(arrOrString)
        n = self.n = len(arr)
        code = {v: k for k, v in enumerate(sorted(set(arr)))}  # (each value's place among the distinct values)
        rank = [code[v] for v in arr]
        sa = sorted(range(n), key=rank.__getitem__)
        classes = len(code)
        k = 1
        while classes < n:  # (sorted by the first k values; done once every suffix is in a class of its own)
            # by the second half first (a suffix too short to have one comes first), then a stable counting sort by
            # the first half
            byHalf = list(range(n - k, n)) + [i - k for i in sa if i >= k]
            start = [0] * (classes + 1)
            for r in rank:
                start[r + 1] += 1
            for c in range(classes):
                start[c + 1] += start[c]
            for i in byHalf:
                r = rank[i]
                sa[start[r]] = i
                start[r] += 1
            newRank = [0] * n
            c = 0
            prev = sa[0]
            prevKey = (rank[prev], rank[prev + k] if prev + k < n else -1)
            for t in range(1, n):
                i = sa[t]
                key = (rank[i], rank[i + k] if i + k < n else -1)
                if key != prevKey:
                    c += 1
                    prevKey = key
                newRank[i] = c
            rank = newRank
            classes = c + 1
            k *= 2
        self.sa, self.rank = sa, rank
        # Kasai: lcp[t] = common prefix of the suffixes at sa[t-1] and sa[t]; walking i in text order, it drops by at
        # most 1 per step, so O(N) in all
        lcp = self.lcp = [0] * n
        h = 0
        for i in range(n):
            t = rank[i]
            if t == 0:
                h = 0
                continue
            j = sa[t - 1]
            while i + h < n and j + h < n and arr[i + h] == arr[j + h]:
                h += 1
            lcp[t] = h
            if h:
                h -= 1
        # table[p][t] = min of lcp[t .. t + 2^p - 1]
        table = self.table = [lcp]
        p = 1
        while (1 << p) <= n:
            last, half = table[-1], 1 << (p - 1)
            table.append([min(last[t], last[t + half]) for t in range(n - (1 << p) + 1)])
            p += 1

    # O(1) -- the length of the array
    def size(self):
        return self.n

    # O(N) -- the whole array as a list
    def getAll(self):
        return list(self.arr)

    # O(1) -- a[i]; needs 0 <= i < size(), else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.size():
            raise IndexError(f"pointGet: needs 0 <= i < size(), got i = {i}, n = {self.size()}")
        return self.arr[i]

    # O(1) -- how many values match going right from a[i] and a[j]: the largest k with a[i..i+k-1] == a[j..j+k-1] (0
    # when
    # a[i] != a[j]; i == j gives n - i); needs 0 <= i < n and 0 <= j < n, else raises IndexError
    def longestCommonPrefix(self, i, j):
        n = self.n
        if not (0 <= i < n and 0 <= j < n):
            raise IndexError(f"longestCommonPrefix: needs 0 <= i < n and 0 <= j < n, got i = {i}, j = {j}, n = {n}")
        return self._lcp(i, j)

    # O(1) -- are a[l1..r1] and a[l2..r2] equal (same length, and the suffixes there share at least that much); needs
    # 0 <= l1 <= r1 < size() and 0 <= l2 <= r2 < size(), else IndexError
    def rangesEqual(self, l1, r1, l2, r2):
        if not (0 <= l1 <= r1 < self.size() and 0 <= l2 <= r2 < self.size()):
            raise IndexError(f"rangesEqual: needs 0 <= l1 <= r1 < size() and 0 <= l2 <= r2 < size(), got "
                             f"l1 = {l1}, r1 = {r1}, l2 = {l2}, r2 = {r2}, n = {self.size()}")
        return r1 - l1 == r2 - l2 and self._lcp(l1, l2) > r1 - l1

    # O(1) -- compares a[l1..r1] with a[l2..r2] lexicographically: 1 if the first is greater, 0 if they are equal, -1
    # if it is smaller (a proper prefix is the smaller one), not a bool: when they differ before either ends, the
    # suffixes' order in the suffix array is the answer; needs 0 <= l1 <= r1 < size() and 0 <= l2 <= r2 < size(), else
    # IndexError
    def isLexicographicallyGreater(self, l1, r1, l2, r2):
        if not (0 <= l1 <= r1 < self.size() and 0 <= l2 <= r2 < self.size()):
            raise IndexError(
                f"isLexicographicallyGreater: needs 0 <= l1 <= r1 < size() and 0 <= l2 <= r2 < size(), got "
                             f"l1 = {l1}, r1 = {r1}, l2 = {l2}, r2 = {r2}, n = {self.size()}")
        len1, len2 = r1 - l1 + 1, r2 - l2 + 1
        if self._lcp(l1, l2) >= min(len1, len2):
            return (len1 > len2) - (len1 < len2)
        return 1 if self.rank[l1] > self.rank[l2] else -1

    # ---- internals ----

    def _lcp(self, i, j):  # common prefix of the suffixes at i and j: the min of lcp between their places in sa
        if i == j:
            return self.n - i
        x, y = self.rank[i], self.rank[j]
        if x > y:
            x, y = y, x
        x += 1
        p = (y - x + 1).bit_length() - 1
        row = self.table[p]
        return min(row[x], row[y - (1 << p) + 1])
