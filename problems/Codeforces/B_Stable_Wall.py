DEBUG = False
debug = print if DEBUG else lambda *args, **kwargs: None


from collections import defaultdict

t = int(input())

def solve():
    debug('=======')
    H, W = map(int, input().split())
    layers = []

    maskCounts = defaultdict(int)

    def layerToMask(layer):
        mask = 0
        for c in range(W):
            if layer[c] == '#':
                mask |= (1 << c)
        return mask

    for _ in range(H):
        layer = input()
        mask = layerToMask(layer)
        maskCounts[bin(mask)[2:]] += 1
        layers.append(layer)
    
    debug(maskCounts)
    
    # debug(layers)

    frq = [0] * W
    for layer in layers:
        for c in range(W):
            if layer[c] == '#':
                frq[c] += 1
    
    debug(frq)

    living = 0
    for c in range(W):
        if frq[c]:
            living |= (1 << c)
    
    for i in range(H):
        s = bin(living)[2:]
        debug(f'{s=}')
        if not maskCounts[s]:
            print('NO')
            return
        maskCounts[s] -= 1

        nliving = living
        for c in range(W):
            if living & (1 << c):
                frq[c] -= 1
                if not frq[c]:
                    nliving ^= (1 << c)
        
        living = nliving
        
        debug(f'n living: {bin(nliving)}')
    
    print('YES')
    
    

    

for _ in range(t):
    solve()
