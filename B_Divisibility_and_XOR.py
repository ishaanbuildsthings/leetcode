t = int(input())

def solve():
    MX = (2**61) - 1
    n, k = map(int, input().split())
    # res = [1, 3, 6, 12, 24]
    res = [1, 3]

    runningXor = 1 ^ 3
    # must get 2^1, which is 1^3
    if n == 1:
        if k > 2:
            print('NO')
            return
        print('YES')
        print(2)
        print(*[1, 3])
        return
    
    for i in range(100):
        gain = res[-1] * 2
        if gain > MX:
            break
        runningXor ^= gain
        res.append(gain)
        if runningXor == 2**n:
            break
    
    if runningXor != 2**n:
        print('NO')
        return

    if len(res) < k:
        print('NO')
        return
    
    print('YES')
    print(len(res))
    print(*res)
    

    


for _ in range(t):
    solve()