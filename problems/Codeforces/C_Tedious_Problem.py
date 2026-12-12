from math import inf
t = int(input())

def solve():
    n, x = map(int, input().split())
    A = list(map(int, input().split()))
    # print(A)
    res = []
    nums = []

    for i, v in enumerate(A):
        prev = -inf if i == 0 else nums[i-1]
        if v >= prev:
            res.append('-')
            nums.append(v)
            continue
        mult = v * x
        add = v + x

        if max(mult, add) < prev:
            print(-1)
            return
        
        smaller = min(mult, add)
        bigger = max(mult, add)

        if smaller >= prev:
            if smaller == add:
                res.append('+')
                nums.append(smaller)
                continue
            res.append('*')
            nums.append(smaller)
            continue
        
        if bigger == add:
            res.append('+')
            nums.append(bigger)
        else:
            res.append('*')
            nums.append(bigger)
    
    print(''.join(res))

    
for _ in range(t):
    solve()