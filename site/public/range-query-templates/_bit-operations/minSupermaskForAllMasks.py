# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/bit-operations/minSupermaskForAllMasks.py

# res[mask] = the smallest of arr's values that is a supermask of mask (v & mask == mask), for every mask below 2^B;
# -1 where no value is
# B = number of bits in max(arr), so res has exactly 2^B entries, one per mask 0 .. 2^B - 1: the smallest power of 2
# above max(arr) (max(arr) = 5 -> 8 entries; 1 entry if arr is empty or all 0); values must be >= 0
# minSupermaskForAllMasks([1, 4, 5]) -> [1, 1, -1, -1, 4, 5, -1, -1]   # res[4] = 4
# O(B * 2^B + N)
def minSupermaskForAllMasks(arr):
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
            raise ValueError(f"minSupermaskForAllMasks: {v} is negative")
    n = 1 << max(arr, default=0).bit_length()
    # n stands for "no value" until the end: it is above every value, so min works as it is
    res = [n] * n
    for v in arr:
        res[v] = v
    for lo, hi in bitPairs(n):
        res[lo] = map(min, res[lo], res[hi])
    return [-1 if v == n else v for v in res]
