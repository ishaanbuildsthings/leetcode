from collections import defaultdict, deque
from math import inf
import heapq

# DEBUG = False
# debug = print if DEBUG else lambda *args, **kwargs: None

t = int(input())

def solve():
    # debug('-------------------')
    numBranches, numEdges, startNode = map(int, input().split())


    heights = list(map(int, input().split()))

    g = [[] for _ in range(numBranches + 1)]
    ups = [[] for _ in range(numBranches + 1)] # maps NODE -> [(secondHeight, secondNode), ...]
    for i in range(numEdges):
        a, b = map(int, input().split())
        # a -= 1
        # b -= 1
        g[a].append(b)
        g[b].append(a)

        ha = heights[a-1]
        hb = heights[b-1]
        mn = min(ha, hb)
        mx = max(ha, hb)

        if ha <= hb:
            ups[a].append((hb, b))
        elif hb <= ha:
            ups[b].append((ha, a))
    
    for bucket in ups:
        bucket.sort(reverse=True)
    
    # debug(ups)
    
    res = [inf] * (numBranches + 1)
    q = deque() # holds (dist, node, cameFromAboveHeight or None)
    q.append((0, startNode, None))
    # seen = set() # holds (node, cameFromAboveHeight or None)
    # seen.add((startNode, None)) # holds (node, cameFromAboveHeight or None)

    processed = [False] * (numBranches + 1) # for direct jumps down
    processedAbove = [False] * (numBranches + 1)
    while q:
        # debug('---------')
        dist, node, cameFromAbove = q.popleft()
        # debug(f'processing node={node} cameFromAbove={cameFromAbove} dist={dist}')
        res[node] = min(res[node], dist)
        # h1 = heights[node]
        h1 = heights[node - 1]

        spring = -inf
        if cameFromAbove is not None:
            spring = cameFromAbove - h1

        # direct jumps down, only need to do once
        if not processed[node]:
            for outgoing in g[node]:
                # h2 = heights[outgoing]
                h2 = heights[outgoing - 1]


                # direct jump
                if h1 >= h2:
                    # if (outgoing, h1) not in seen:
                        # seen.add((outgoing, h1))
                    q.append((dist + 1, outgoing, h1))
                
            processed[node] = True



        # chain straight down for free, only need to do once
        if not processedAbove[node] and cameFromAbove is not None:
            for outgoing in g[node]:
                h2 = heights[outgoing - 1]
                # chain straight down for free
                if h1 >= h2 and spring != -inf:
                    # if (outgoing, None) not in seen:
                        # seen.add((outgoing, None))
                    q.appendleft((dist, outgoing, None))
        
            processedAbove[node] = True






        # chain up for free
        if cameFromAbove is not None:
            bucket = ups[node] # holds (upHeight, upNode)

            # while we have ups and the smallest upheight 
            while bucket and spring >= bucket[-1][0] - cameFromAbove:
                outgoingUpHeight, outgoingUpNode = bucket.pop()
                # if (outgoingUpNode, None) not in seen:
                    # seen.add((outgoingUpNode, None))
                q.appendleft((dist, outgoingUpNode, None))


            
    res = res[1:]
    res = [x if x != inf else -1 for x in res]
    
    print(*res)
            



for _ in range(t):
    solve()