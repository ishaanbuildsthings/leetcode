    from collections import defaultdict, deque
    
    def connectedComponents(edges):
    g = defaultdict(list)
    for a, b in edges:
        g[a].append(b)
        g[b].append(a)
    seen = set()
    comps = []
    for start in g:
        if start in seen:
            continue
        q = deque([start])
        seen.add(start)
        comp = []
        while q:
            u = q.popleft()
            comp.append(u)
            for v in g[u]:
                if v not in seen:
                    seen.add(v)
                    q.append(v)
        comps.append(sorted(comp))
    return comps
    
    class Solution:
    def maxAlternatingSum(self, nums: List[int], swaps: List[List[int]]) -> int:
    
        comps = connectedComponents(swaps)
        # print(f'{comps=}')
    
        # handle ones not in swaps
        inswap = set()
        for a, b in swaps:
            inswap.add(a)
            inswap.add(b)
    
        res = 0
        for i in range(len(nums)):
            if i not in inswap:
                if i % 2 == 0:
                    res += nums[i]
                else:
                    res -= nums[i]
    
        # print(f'res after fixed ones: {res}')
    
        for cmp in comps:
            vals = [nums[x] for x in cmp]
            vals.sort(reverse=True)
            evens = sum(x % 2 == 0 for x in cmp)
            print(f'{evens=}')
            res += sum(vals[:evens])
            res -= sum(vals[evens:])
    
        return res
                
        
        