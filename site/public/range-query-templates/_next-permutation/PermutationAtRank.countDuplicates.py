# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/next-permutation/PermutationAtRank.countDuplicates.py

# The k-th (1-indexed) of all N! rearrangements of items, sorted lexicographically (items: a list of any comparable
# values, or a string; the inverse of permutationRank with duplicates counted). Equal values count as different items:
# "aab" has 6 rearrangements, the 2 copies of each distinct one sitting next to each other. A k past N! loops around
#
# permutationAtRank("abc", 6)       -> "cba"
# permutationAtRank("aabaa", 49)    -> "aabaa"    (ranks 49 to 72 are all "aabaa": 4! * 1! copies)
# permutationAtRank([3, 1, 2], 5)   -> [3, 1, 2]
#
# Needs k >= 1. O(N log N) while k fits in 64 bits; a far larger k (or many repeated values) also pays for big integers
def permutationAtRank(items, k):
    if k < 1:
        raise ValueError(f"permutationAtRank: needs k >= 1, got {k}")
    n = len(items)
    first = sorted(items)  # rank 1
    vals, rk = [], [0] * n
    for i in range(n):
        if not vals or vals[-1] < first[i]:
            vals.append(first[i])
        rk[i] = len(vals) - 1
    d = len(vals)

    copies = 1  # how many of the N! rearrangements equal each distinct one: the product of count! per value
    run = 0
    for i in range(n):
        run = run + 1 if i and rk[i] == rk[i - 1] else 1
        copies *= run
    steps = (k - 1) // copies  # how many distinct rearrangements past the smallest
    while True:  # at most twice: once more if k loops around
        if steps == 0:
            return "".join(first) if isinstance(items, str) else first
        cap = (steps + 1) * (n + 1)
        cnt = [0] * d
        fen = [0] * (d + 1)
        arrangements, after, afterNext = 1, 0, 0
        s = n
        while after < steps and s > 0:
            s -= 1
            v, length = rk[s], n - s
            cnt[v] += 1
            i = v + 1
            while i <= d:
                fen[i] += 1
                i += i & -i
            atMost, i = 0, v + 1
            while i > 0:
                atMost += fen[i]
                i -= i & -i
            arrangements = min(cap, arrangements * length // cnt[v])
            afterNext = after
            after = min(cap, after + arrangements * (length - atMost) // length)
        if after >= steps:
            break
        steps %= arrangements  # fewer than k rearrangements in all (arrangements is exact here): loop around

    v, length = rk[s], n - s
    r = steps - afterNext - 1
    w = v + 1
    while True:
        if cnt[w]:
            c = arrangements * cnt[w] // length
            if r < c:
                break
            r -= c
        w += 1

    rest = sorted(rk[s:])
    rest.remove(w)
    m = t = len(rest)
    tc = [0] * d
    tailCount = 1
    while tailCount <= r:
        t -= 1
        tc[rest[t]] += 1
        tailCount = tailCount * (m - t) // tc[rest[t]]
    lo = rest[t] if t < m else 0
    for pos in range(t, m):
        x = lo
        while True:
            if tc[x]:
                c = tailCount * tc[x] // (m - pos)
                if r < c:
                    rest[pos] = x
                    tc[x] -= 1
                    tailCount = c
                    break
                r -= c
            x += 1

    out = first[:s] + [vals[w]] + [vals[j] for j in rest]
    return "".join(out) if isinstance(items, str) else out
