# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/bit-operations/maxTwoSupermasksForAllMasks.py

# res[mask] = (the largest, the second largest) of arr's values that are supermasks of mask (v & mask == mask),
# for every mask below 2^B; -1 in a slot with no such value. Two equal values at different indexes count as two:
# [5, 5] -> (5, 5)
# B = number of bits in max(arr), so res has exactly 2^B entries, one per mask 0 .. 2^B - 1: the smallest power of 2
# above max(arr) (max(arr) = 5 -> 8 entries; 1 entry if arr is empty or all 0); values must be >= 0
# maxTwoSupermasksForAllMasks([1, 2, 3]) -> [(3, 2), (3, 1), (3, 2), (3, -1)]   # res[1] = (3, 1)
# O(B * 2^B + N)
def maxTwoSupermasksForAllMasks(arr):
    def bitPairs(n):
        # bit by bit: slice pairs (indexes without the bit, the same indexes with it), C-speed work on slices
        half = 1
        while half < n:
            step = 2 * half
            if half <= n // step:
                for off in range(half):
                    yield slice(off, n, step), slice(off + half, n, step)
            else:
                for start in range(0, n, step):
                    yield slice(start, start + half), slice(start + half, start + step)
            half = step
    for v in arr:
        if v < 0:
            raise ValueError(f"maxTwoSupermasksForAllMasks: {v} is negative")
    n = 1 << max(arr, default=0).bit_length()
    best, second = [-1] * n, [-1] * n
    for v in arr:
        if best[v] == -1:
            best[v] = v
        else:
            second[v] = v  # (the same value again)
    for lo, hi in bitPairs(n):
        mine, theirs = best[lo], best[hi]
        # the second best of two groups: the worse of the two bests, or one of the two seconds
        second[lo] = map(max, map(min, mine, theirs), second[lo], second[hi])
        best[lo] = map(max, mine, theirs)
    return list(zip(best, second))
