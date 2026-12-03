class Solution:
    def countPaths(self, n: int, roads: list[list[int]]) -> int:
        minD = [inf] * n
        waysAtMinD = [0] * n
        minD[0] = 0
        waysAtMinD[0] = 1
        MOD = 10**9 + 7
        heap = [(0, 0)] # holds (dist, node)

        g = [[] for _ in range(n)]
        for a, b, w in roads:
            g[a].append((b, w))
            g[b].append((a, w))

        while heap:
            dist, node = heapq.heappop(heap)
            if dist != minD[node]:
                continue
            for adjNode, weight in g[node]:
                ndist = dist + weight
                if minD[adjNode] < ndist:
                    continue
                if minD[adjNode] > ndist:
                    minD[adjNode] = ndist
                    waysAtMinD[adjNode] = waysAtMinD[node]
                    heapq.heappush(heap, (ndist, adjNode))
                    continue
                waysAtMinD[adjNode] = (waysAtMinD[adjNode] + waysAtMinD[node]) % MOD
        
        return waysAtMinD[-1]
            