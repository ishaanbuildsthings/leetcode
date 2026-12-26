# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/interactive/interactive.py

import sys

input = lambda: sys.stdin.readline().strip()

# ask(5) prints "? 5"
# ask(2, 7) prints "? 2 7"
# ask(True, 2.5) prints "? True 2.5"
# ask(*[4, 1, 2]) prints "? 4 1 2"
# WRONG: ask([4, 1, 2]) prints "? [4, 1, 2]"
def ask(*args):
    print('?', *args, flush=True)
    return int(input())

# answer(6) prints "! 6"
def answer(*args):
    print('!', *args, flush=True)


# example: guess hidden in 1...n, we get back 1 or 0
def findHiddenNumber(n):
    lo = 1
    hi = n
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if ask(mid):
            lo = mid
        else:
            hi = mid - 1
    return lo
