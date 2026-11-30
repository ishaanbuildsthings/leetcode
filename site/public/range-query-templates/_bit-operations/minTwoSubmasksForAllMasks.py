# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/bit-operations/minTwoSubmasksForAllMasks.py

# res[mask] = (the smallest, the second smallest) of arr's values that are submasks of mask (v & mask == v),
# for every mask below 2^B; -1 in a slot with no such value. Two equal values at different indexes count as two:
# [5, 5] -> (5, 5)
# B = number of bits in max(arr), so res has exactly 2^B entries, one per mask 0 .. 2^B - 1: the smallest power of 2
# above max(arr) (max(arr) = 5 -> 8 entries; 1 entry if arr is empty or all 0); values must be >= 0
# minTwoSubmasksForAllMasks([1, 2, 3]) -> [(-1, -1), (1, -1), (2, -1), (1, 2)]   # res[3] = (1, 2)
# O(B * 2^B + N)
def minTwoSubmasksForAllMasks(arr):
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
            raise ValueError(f"minTwoSubmasksForAllMasks: {v} is negative")
    n = 1 << max(arr, default=0).bit_length()
    # n stands for "no value" until the end: it is above every value, so min works as it is
    best, second = [n] * n, [n] * n
    for v in arr:
        if best[v] == n:
            best[v] = v
        else:
            second[v] = v  # (the same value again)
    for lo, hi in bitPairs(n):
        mine, theirs = best[hi], best[lo]
        # the second best of two groups: the worse of the two bests, or one of the two seconds
        second[hi] = map(min, map(max, mine, theirs), second[hi], second[lo])
        best[hi] = map(min, mine, theirs)
    return [(-1 if a == n else a, -1 if b == n else b) for a, b in zip(best, second)]
