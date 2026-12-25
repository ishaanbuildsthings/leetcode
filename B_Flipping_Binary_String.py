import random
DEBUG = False
debug = print if DEBUG else lambda *args, **kwargs: None

t = int(input())

# def solve(tc):
def solve():
    debug('=======')


    # n = len(tc)
    # s = tc


    n = int(input())
    s = input()
    # debug(f'{s=}')

    win = False
    ones = sum(int(x) for x in s)
    zeroes = n - ones

    if not ones:
        print(0)
        return []

    debug(f'{ones=} {zeroes=}')

    # click every 1
    newOne = (ones % 2)
    newZero = ones % 2

    if newOne == newZero == 0:
        print(ones)
        res = []
        for i, v in enumerate(s):
            if v == '1':
                res.append(i + 1)
        if res:
            print(*res)
        return res
    
    # click every 0
    newOne = (zeroes % 2) ^ 1
    newZeroes = (zeroes % 2) ^ 1
    debug(f'{newOne=} {newZeroes=}')
    if newOne == newZeroes == 0:
        print(zeroes)
        res = []
        for i, v in enumerate(s):
            if v == '0':
                res.append(i + 1)
        if res:
            print(*res)
        return res

    # click everything
    toggle = True if n % 2 == 0 else False

    
    print(-1)
    return -1
    
def gen():
    tc = []
    for i in range(4):
        r = random.randint(0, 1)
        tc.append(r)
    return ''.join([str(x) for x in tc])

def check(s, ops):
    arr = list(s)
    arr = [int(x) for x in s]
    for op in ops:
        i = op - 1
        for j in range(len(arr)):
            if j == i:
                continue
            arr[j] ^= 1
    return max(arr) == 0

def brute(tc):
    n = len(tc)
    fmask = (1 << n) - 1
    for mask in range(fmask + 1):
        # mask = 11
        arr = list([int(x) for x in tc])
        print(f'{arr=}')
        for i in range(n):                
            if mask & (1 << i):
                for j in range(n):
                    if j == i:
                        continue
                    arr[j] ^= 1
        if max(arr) == 0:
            return True, bin(mask)[2:]
    return False, 0


# fails = 0
# negs = 0
# for test in range(1000):
#     # tc = gen()
#     tc = '1101'
#     bruted=  brute(tc)
    
#     answer = solve(tc)

#     print(f'{tc=} {bruted=} {answer=}')
#     if answer == -1:
#         negs += 1
#         if bruted[0]:
#             print(f'BAD, :{tc}')
#             print(bruted[1])
#         continue
#     checked = check(tc, answer)
#     if not checked:
#         print(f'fail, tc: {tc}')
#         fails += 1

# print(fails)
# print(negs)



for _ in range(t):
    solve()