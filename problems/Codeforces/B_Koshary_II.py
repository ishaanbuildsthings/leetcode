from math import ceil
t = int(input())
def solve():
    target, jumps = map(int, input().split())
    # compute max dist
    threes = ceil(jumps / 2)
    twos = jumps - threes
    maxDist = (3 * threes) + (2 * twos)

    # compute min dist
    ones = ceil(jumps / 2)
    twos = jumps - ones
    minDist = (1 * ones) + (2 * twos)

    if not (minDist <= target <= maxDist):
        print('NO')
        return
    
    print('YES')


for _ in range(t):
    solve()