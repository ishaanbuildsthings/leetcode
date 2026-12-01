class Solution:
    def minCost(self, n: int, edges: List[List[int]], k: int) -> int:
        def f(x):
            g = [[] for _ in range(n)]
            for a, b, w in edges:
                if w <= x:
                    g[a].append(b)
                    g[b].append(a)
            seen = {0}
            q = deque([0])
            steps = 0
            while q:
                length = len(q)
                for _ in range(length):
                    p = q.popleft()
                    if p == n - 1:
                        return steps <= k
                    for adj in g[p]:
                        if adj in seen:
                            continue
                        seen.add(adj)
                        q.append(adj)
                steps += 1
        
        l = 0
        r = max(e[2] for e in edges)
        res = None
        while l <= r:
            m = (r+l)//2
            if f(m):
                res = m
                r = m - 1
            else:
                l = m + 1
        return res if res is not None else -1

