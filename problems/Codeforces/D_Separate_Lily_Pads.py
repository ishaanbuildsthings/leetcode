from collections import defaultdict
import heapq
import math
import random
t = int(input())

DEBUG = False
debug = print if DEBUG else lambda *args, **kwargs: None

# def gen():
#     n = random.randint(1, 2)
#     A = []
#     for i in range(n):
#         v = random.randint(1, 100)
#         A.append(v)
#     return A

def solve():
    # debug('========')
    n = int(input())
    A = list(map(int, input().split()))
    frq = defaultdict(int)
        
    
    pow2 = defaultdict(int) # maps raw power of 2 to current count
    heap = []
    seen = set()
    for v in A:
        if bin(v).count('1') == 1:
            pow2[str(v)] += 1
        else:
            frq[str(v)] += 1
            if str(v) in seen:
                continue
            heapq.heappush(heap, v)
            seen.add(str(v))
    
    
    # debug(pow2)

    
    # debug(f'{heap=}')

    res = 0

    powers = [1]
    for i in range(200):
        powers.append(2 * powers[-1])


    def getNext(num):
        e = 0
        curr = num
        while curr > 1 and curr % 2 == 0:
            curr //= 2
            e += 1
        return num + powers[e]

    while heap:
        v = heapq.heappop(heap)
        # debug(f'popped v: {v}')
        cnt = frq[str(v)]
        if cnt == 1:
            continue
        if cnt == 0:
            continue
        res += cnt - 1
        # debug(f'gained to res: {cnt-1}')
        nxt = getNext(v)
        # debug(f'nxt num: {nxt}')

        # if next is a power of 2
        if bin(nxt).count('1') == 1:
            frq[str(v)] = 1
            # debug(f'gaining to next power: {cnt-1}')
            pow2[str(nxt)] += (cnt - 1)
        else:
            frq[str(v)] = 1
            old = frq[str(nxt)]
            frq[str(nxt)] += cnt - 1
            if not old:
                heapq.heappush(heap, nxt)
    
    # debug(f'init res: {res}')
    # debug(f'pow2 now: {pow2}')

    if not pow2:
        print(res)
        return
    
    uniqPowers = list(pow2.keys())
    uniqPowers = sorted([int(x) for x in uniqPowers])
    uniqPowers = [str(x) for x in uniqPowers]
    # debug(f'{uniqPowers=}')
    # uniqPowers = [int(x) for x in uniqPowers]


    # debug(f'{uniqPowers=}')

    for i in range(len(uniqPowers) - 1):
        cnt = pow2[uniqPowers[i]]
        pwr = int(uniqPowers[i])
        nxtPwr = int(uniqPowers[i+1])
        # debug(f'nxt pwr: {nxtPwr} pwr: {pwr}')
        steps = (nxtPwr // pwr).bit_length() - 1 # how far to reach next power

        # if we can disperse all before steps, do so
        cost = (cnt-1) * cnt // 2

        slots = steps # 1->4 gives [1, 2] as slots
        if slots >= cnt:
            pow2[str(pwr)] = 0
            res += cost
            continue
        
        
        # bring up to next power
        gain = cnt - slots
        res += (slots - 1) * slots // 2 + gain * steps
        pow2[str(nxtPwr)] += gain
        pow2[str(pwr)] = 0

        # debug(f'{steps=}')
    
    lastCnt = pow2[uniqPowers[-1]]
    lastCost = (lastCnt-1) * lastCnt // 2
    res += lastCost
    
    print(res)



# for _ in range(1000):
#     A = gen()
#     n = len(A)
#     solve(n, A)





for _ in range(t):
    solve()


# Traceback (most recent call last):
#   File "/Users/ishaanagrawal/code/leetcode/D_Separate_Lily_Pads.py", line 125, in <module>
#     solve(n, A)
#   File "/Users/ishaanagrawal/code/leetcode/D_Separate_Lily_Pads.py", line 97, in solve
#     steps = int(math.log2(nxtPwr // pwr)) # how far to reach next power
# ValueError: math domain error