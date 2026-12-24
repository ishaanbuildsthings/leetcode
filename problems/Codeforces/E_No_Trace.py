t = int(input())
from collections import defaultdict

DEBUG = False
debug = print if DEBUG else lambda *args, **kwargs: None

def solve():
    debug('----')
    n = int(input())
    commands = []
    for _ in range(n):
        v = input()
        debug(f'{v=}')
        if v == 'S':
            commands.append('S')
        else:
            v = v[2:]
            commands.append(('T', int(v)))
    
    debug(commands)

    frq = defaultdict(int) # maps (parity, gainleft, gainright) -> cnt
    frq[str(0), str(0), str(0)] = 1

    # how many sequences have even # of swaps and 0 net gain
    res = 0

    parity = 0
    gainLeft = 0
    gainRight = 0
    for cmd in commands:
        if cmd == 'S':
            parity ^= 1
        else:
            if parity == 0:
                gainLeft += cmd[1]
                gainRight -= cmd[1]
            else:
                gainRight += cmd[1]
                gainLeft -= cmd[1]
        
        if parity == 0:
            desire = (str(0), str(gainLeft), str(gainRight))
            res += frq[desire]
        else:
            desire = (str(1), str(gainLeft), str(gainRight))
            res += frq[desire]
        
        frq[str(parity), str(gainLeft), str(gainRight)] += 1

        # debug(f'curr parity: {parity}')
        # debug(f'curr left: {gainLeft} and right: {gainRight}')
    
    print(res)



for _ in range(t):
    solve()
