# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/next-permutation/PermutationRank.py

# Where arrOrString sits among all of its distinct rearrangements, sorted lexicographically, 1-indexed
# (a list of any comparable values, or a string). Equal values are interchangeable: "aab" has 3 rearrangements, not 6
#
# permutationRank("cba", None)          -> 6        exact (Python big integers)
# permutationRank("aabaa", None)        -> 3        (aaaab, aaaba, aabaa)
# permutationRank([3, 1, 2], 10**9 + 7) -> 5        modded: mod must be a prime > len(arrOrString)
#
# O(N log N) with a mod; with None the exact answer can have up to N log N bits, so it also pays for big integers
def permutationRank(arrOrString, mod):
    n = len(arrOrString)
    if mod is not None and mod <= n:
        raise ValueError(f"permutationRank: mod must be a prime > len(arrOrString) = {n}, got {mod}")

    rk = [0] * n
    order = sorted(range(n), key=lambda i: arrOrString[i])
    d = 0
    for k in range(n):
        if k and arrOrString[order[k - 1]] < arrOrString[order[k]]:
            d += 1
        rk[order[k]] = d
    d += 1

    if mod is not None:
        inv = [0, 1] + [0] * max(0, n - 1)
        for i in range(2, n + 1):
            inv[i] = (mod - (mod // i) * inv[mod % i] % mod) % mod

    cnt = [0] * d
    fen = [0] * (d + 1)
    arrangements = 1  # distinct rearrangements of the suffix from s on
    smaller = 0  # how many rearrangements of the suffix from s on come before it
    for s in range(n - 1, -1, -1):
        v, length = rk[s], n - s
        cnt[v] += 1
        i = v + 1
        while i <= d:
            fen[i] += 1
            i += i & -i
        below, i = 0, v
        while i > 0:
            below += fen[i]
            i -= i & -i
        # the suffix's rearrangements, split evenly by first value: below / length of them start smaller
        if mod is None:
            arrangements = arrangements * length // cnt[v]
            smaller += arrangements * below // length
        else:
            arrangements = arrangements * length % mod * inv[cnt[v]] % mod
            smaller = (smaller + arrangements * below % mod * inv[length]) % mod

    return smaller + 1 if mod is None else (smaller + 1) % mod
