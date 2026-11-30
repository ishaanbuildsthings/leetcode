# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/next-permutation/NextPermutation.inplace.py

# Rearranges sequence into the next larger arrangement in place and returns True, or returns False (sequence
# unchanged) if it is the largest; consecutive calls cost O(1) amortized, unless almost every value is the same
# sequence: a list of values that compare with each other: negatives, floats, chars, tuples ok
def nextPermutation(sequence):
    i = len(sequence) - 2
    while i >= 0 and not sequence[i] < sequence[i + 1]:
        i -= 1
    if i < 0:
        return False
    j = len(sequence) - 1
    while not sequence[i] < sequence[j]:
        j -= 1
    sequence[i], sequence[j] = sequence[j], sequence[i]
    sequence[i + 1:] = reversed(sequence[i + 1:])
    return True


# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/bubble-sort/MinSwapsToTarget.py

# Minimum adjacent swaps to turn sequence into target, or -1 if target isn't a rearrangement of sequence
# sequence, target: lists or strings of values that compare with each other: negatives, floats, chars, tuples ok
def minAdjacentSwapsToTarget(sequence, target):
    n = len(sequence)
    if len(target) != n:
        return -1

    fromOrder = sorted(range(n), key=lambda i: sequence[i])
    toOrder = sorted(range(n), key=lambda i: target[i])
    dest = [0] * n
    for i, j in zip(fromOrder, toOrder):
        if sequence[i] != target[j]:
            return -1
        dest[i] = j

    tree = [0] * (n + 1)
    swaps = 0
    for i in range(n - 1, -1, -1):
        idx = dest[i]
        while idx > 0:
            swaps += tree[idx]
            idx -= idx & -idx
        idx = dest[i] + 1
        while idx <= n:
            tree[idx] += 1
            idx += idx & -idx

    return swaps


class Solution:
    def getMinSwaps(self, num: str, k: int) -> int:
        arr = [x for x in num]
        for _ in range(k):
            nextPermutation(arr)
        
        return minAdjacentSwapsToTarget(list(num), arr)