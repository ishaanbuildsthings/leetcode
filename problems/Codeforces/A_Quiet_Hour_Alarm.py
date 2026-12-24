t = int(input())

def solve():
    # print('----')
    a, d, l, r, k = map(int, input().split())
    # normal time is going to be a + (d * (rings-1))
    normalEnd = a + (d * (k - 1))
    
    delay = 0
    for i in range(k):
        time = a + (d * i)
        # print(f'{time=}')
        if l <= time <= r:
            delay = r + 1 - time
            break
    
    print(normalEnd + delay)

for _ in range(t):
    solve()