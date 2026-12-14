# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/bisects/sortedListBisects.py

from sortedcontainers import SortedList

# Counts and nearest values around x in a SortedList (duplicates allowed).
# Counts return an int; the value searches return the value, or None if nothing qualifies.
# Each function is O(log n) or O(1).
#
#   sl = SortedList([1, 3, 3, 7])
#   countLtX(sl, 3)          -> 1
#   countGteX(sl, 3)         -> 3
#   countInRange(sl, 2, 7)   -> 3
#   largestLtX(sl, 3)        -> 1
#   smallestGtX(sl, 3)       -> 7
#   smallestGtX(sl, 7)       -> None

# count of elements < X 
def countLtX(sl, x):
    return sl.bisect_left(x)
 
# count of elements <= X 
def countLteX(sl, x):
    return sl.bisect_right(x)
 
# count of elements > X
def countGtX(sl, x):
    return len(sl) - sl.bisect_right(x)
 
# count of elements >= X
def countGteX(sl, x):
    return len(sl) - sl.bisect_left(x)
 
# count of elements in value range L...R
def countInRange(sl, l, r):
    if l > r:
        return 0
    return sl.bisect_right(r) - sl.bisect_left(l)

def largestLtX(sl, x):
    i = sl.bisect_left(x)
    return sl[i - 1] if i else None

def largestLteX(sl, x):
    i = sl.bisect_right(x)
    return sl[i - 1] if i else None

def largestGteX(sl, x):
    return sl[-1] if sl and sl[-1] >= x else None

def largestGtX(sl, x):
    return sl[-1] if sl and sl[-1] > x else None

def smallestGtX(sl, x):
    i = sl.bisect_right(x)
    return sl[i] if i < len(sl) else None

def smallestGteX(sl, x):
    i = sl.bisect_left(x)
    return sl[i] if i < len(sl) else None

def smallestLteX(sl, x):
    return sl[0] if sl and sl[0] <= x else None

def smallestLtX(sl, x):
    return sl[0] if sl and sl[0] < x else None
