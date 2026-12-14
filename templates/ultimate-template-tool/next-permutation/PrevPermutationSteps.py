# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/next-permutation/PrevPermutationSteps.py

# Can pass in a list of any comparable values (ints, longs, negatives, chars) or a string, and a # of steps which can be
# very large
# Returns a new permutation in the same format, that many steps backward, with looping behavior around to the
# lexicographical largest permutation if we step past the lexicographical min
def prevPermutation(arrOrString, steps):
    if steps < 0:
        raise ValueError(f"prevPermutation: needs steps >= 0, got {steps}")
    n = len(arrOrString)
    if steps == 0:
        return arrOrString[:]  # (a string is returned as is)

    # rank the values largest first: stepping back is stepping forward in the reversed order
    vals, rk = [], [0] * n
    for i in sorted(range(n), key=lambda i: arrOrString[i], reverse=True):
        if not vals or arrOrString[i] < vals[-1]:
            vals.append(arrOrString[i])
        rk[i] = len(vals) - 1
    d = len(vals)

    cap = (steps + 1) * (n + 1)
    cnt = [0] * d
    fen = [0] * (d + 1)
    arrangements, before, beforeNext = 1, 0, 0
    s = n
    while before < steps:
        if s == 0:
            # fewer than steps arrangements come before arrOrString: loop around to the largest and count on from there
            r = (steps - before - 1) % arrangements  # arrangements: how many there are in all (or more than steps)
            last = sorted(arrOrString, reverse=True)
            return prevPermutation("".join(last) if isinstance(arrOrString, str) else last, r)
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
        beforeNext = before
        before = min(cap, before + arrangements * (length - atMost) // length)

    v, length = rk[s], n - s
    r = steps - beforeNext - 1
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

    out = list(arrOrString[:s]) + [vals[w]] + [vals[k] for k in rest]
    return "".join(out) if isinstance(arrOrString, str) else out
