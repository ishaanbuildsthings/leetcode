from math import inf

DEBUG = False
debug = print if DEBUG else lambda *args, **kwargs: None

def solve(n, health, reloadTime, A):
    debug(f'===============')
    debug(f'{health=} {reloadTime=}')
    debug(f'{A=}')
    tot = sum(A)

    debug(f'{tot=}')

    fullCycles = (health-1) // tot
    fullReloads = fullCycles
    debug(f'{fullCycles=}')

    costForCyclesAndReloads = (fullReloads * reloadTime) + (fullCycles * n)
    debug(f'{costForCyclesAndReloads=}')

    extraHealth = (health) - (tot * fullCycles)
    debug(f'{extraHealth=}')

    minPf = []
    mn = inf
    for i, v in enumerate(A):
        mn = min(mn, v)
        minPf.append(mn)
    
    maxSuff = [-inf] * n
    mx = -inf
    for i in range(n - 1, -1, -1):
        v = A[i]
        mx = max(mx, v)
        maxSuff[i] = mx
    
    debug(f'{minPf=}')
    debug(f'{maxSuff=}')

    tot = 0

    for i in range(n - 1):
        tot += A[i]

        small = minPf[i]
        big = maxSuff[i+1]

        pfTot = (tot - small + big) if small < big else tot

        if pfTot >= extraHealth:
            return costForCyclesAndReloads + i + 1
    
    return costForCyclesAndReloads + n






t = int(input())
for _ in range(t):
    n, health, reloadTime = map(int, input().split())
    A = list(map(int, input().split()))
    answer = solve(n, health, reloadTime, A)
    print(answer)