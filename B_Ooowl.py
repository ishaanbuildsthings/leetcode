t = int(input())
from math import inf

DEBUG = False
debug = print if DEBUG else lambda *args, **kwargs: None

def solve():
    n, k = map(int, input().split())
    s = input()

    # for each position i need to know the rightmost l, will try to place a w before it
    # or the leftmost w

    costToWL = [0] * n # cost to include a wl in i...
    costToWL[-1] = inf

    pfo = []
    curr = 0
    for c in s:
        if c == 'o':
            curr += 1
        pfo.append(curr)
    
    pfl = []
    curr = 0
    for c in s:
        if c == 'l':
            curr += 1
        pfl.append(curr)
    
    def quer(l, r):
        return pfo[r] - (pfo[l-1] if l else 0)
    
    def querL(l, r):
        return pfl[r] - (pfl[l-1] if l else 0)
    
    rightmostL = [-inf] * n
    leftmostW = [inf] * n
    w = inf
    for i in range(n - 1, -1, -1):
        if s[i] == 'w':
            w = i
        leftmostW[i] = w
    l = -inf
    for i in range(n - 1, -1, -1):
        if s[i] == 'l' and l == -inf:
            l = i
        rightmostL[i] = l

    
    hasL = False
    hasWL = False
    hasW = False

    STATUS_NONE = 0
    STATUS_L = 1
    STATUS_WL = 2
    STATUS_W = 3
    onRight = [0] * n
    for i in range(n - 1, -1, -1):
        c = s[i]
        if c == 'l':
            hasL = True
        if c == 'w':
            hasW = True
            if hasL:
                hasWL = True

        # if hasWL:
        #     costToWL[i] = 0
        # elif hasW:
        #     if i != n - 1:
        #         costToWL[i] = 1
        #     else:
        #         costToWL[i] = inf
        # elif hasL:
        if hasWL:
            # costToWL[i] = 0
            onRight[i] = STATUS_WL
        elif hasL:
            onRight[i] = STATUS_L
        else:
            onRight[i] = STATUS_NONE

        # if not hasL and c == 'l':
        #     hasL = True
        # elif not hasWL and hasL and c == 'w':
        #     hasWL = True
    
    
    res = 0

    for i in range(n - 2):
        debug(f'------- {i=}')
        osLeft = quer(0, i)
        if onRight[i+1] == STATUS_WL:
            spendRight = 0
        else:
            # can we spend 1?
            spendOne = False
            if rightmostL[i + 1] > i + 1:
                spendOne = True
            if leftmostW[i + 1] < n - 1:
                spendOne = True
            if spendOne:
                spendRight = 1
            else:
                spendRight = 2
        
        if spendRight > k:
            continue
        
        debug(f'spend right: {spendRight}')
        
        remainSpend = k - spendRight
        debug(f'remain spend: {remainSpend}')
        slots = i + 1 - osLeft
        debug(f'slots: {slots}')
        usable = min(slots, remainSpend)
        debug(f'usable: {usable}')
        ans = usable + osLeft + 2
        res = max(res, ans)
        debug(f'res now: {res}')
    
    print(res if res > 2 else 0)

        # debug(f'i={i}--------')
        # # 0...i will have os, the right will have wl
        # if onRight[i] == STATUS_WL:
        #     spendRight = 0
        # elif onRight[i] == STATUS_NONE:
        #     spendRight = 2
        # # have just l
        # else:
        #     ells = querL(i + 1, n - 1)
        #     debug(f'ells is: {ells}')
        #     if ells == 1 and s[i+1] == 'l':
        #         debug('spend set to 2')
        #         spendRight = 2
        #     else:
        #         spendRight = 1

        # if spendRight > k:
        #     continue
        # debug(f'{spendRight=}')
        # remain = k - spendRight
        # left = quer(0, i)
        # slots = i + 1 - left
        # usable = min(slots, remain)
        # # debug(f'{left=} {usable=}')
        # leftScore = usable + left + 2
        # res = max(res, leftScore)

        # debug(f'res now: {res}')
    
    # print(res if res > 2 else 0)

for _ in range(t):
    solve()