# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/next-permutation/PermutationRank.countDuplicates.py

# Where arrOrString sits among all N! rearrangements, sorted lexicographically, 1-indexed (a list of any comparable
# values, or a string). Equal values count as different items: "aab" has 6 rearrangements, and the copies equal to
# arrOrString all share its rank, 1 + how many rearrangements are strictly smaller
#
# permutationRank("cba", None)          -> 6        exact (Python big integers)
# permutationRank("aabaa", None)        -> 49       (48 of the 120 come before it)
# permutationRank([3, 1, 2], 10**9 + 7) -> 5        modded: any mod >= 1 (doesn't need to be prime)
#
# O(N log N) with a mod; with None the exact answer can have up to N log N bits, so it also pays for big integers
def permutationRank(arrOrString, mod):
    n = len(arrOrString)
    if mod is not None and mod < 1:
        raise ValueError(f"permutationRank: mod must be >= 1, got {mod}")

    rk = [0] * n
    order = sorted(range(n), key=lambda i: arrOrString[i])
    d = 0
    for k in range(n):
        if k and arrOrString[order[k - 1]] < arrOrString[order[k]]:
            d += 1
        rk[order[k]] = d
    d += 1

    cnt = [0] * d
    fen = [0] * (d + 1)
    restFact = 1  # (length - 1)!: the arrangements of everything after position s
    smaller = 0  # how many rearrangements of the suffix from s on come before it
    for s in range(n - 1, -1, -1):
        v, length = rk[s], n - s
        cnt[v] += 1
        if length > 1:
            restFact = restFact * (length - 1) if mod is None else restFact * (length - 1) % mod
        i = v + 1
        while i <= d:
            fen[i] += 1
            i += i & -i
        below, i = 0, v
        while i > 0:
            below += fen[i]
            i -= i & -i
        # smaller: any of the below smaller values first, then anything after it; or any of the cnt[v] copies of this
        # value first, then a smaller arrangement of the rest
        if mod is None:
            smaller = below * restFact + cnt[v] * smaller
        else:
            smaller = (below * restFact + cnt[v] * smaller) % mod

    return smaller + 1 if mod is None else (smaller + 1) % mod
