import sys
from math import inf
from collections import defaultdict, deque, Counter
import itertools
import random
import heapq
import bisect
from functools import lru_cache

# ====================================================

input = lambda: sys.stdin.readline().strip()

def II():
    return int(input())

def MII():
    return map(int, input().split())

def LII():
    return list(map(int, input().split()))

# ====================================================

fmin = lambda x, y : x if x < y else y
fmax = lambda x, y : x if x > y else y

# ====================================================

DEBUG = True
debug = print if DEBUG else lambda *args, **kwargs: None

# ====================================================

def solve(...):
    

t = II()
for _ in range(t):
    # get inputs here
    solve()