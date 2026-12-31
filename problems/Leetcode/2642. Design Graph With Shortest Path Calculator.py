class Graph:

    def __init__(self, n: int, edges: List[List[int]]):
        self.n = n
        self.g = [[] for _ in range(n)]
        for a, b, w in edges:
            self.g[a].append((b, w))

    def addEdge(self, edge: List[int]) -> None:
        self.g[edge[0]].append((edge[1], edge[2]))

    def shortestPath(self, node1: int, node2: int) -> int:
        minD = [inf] * self.n
        heap = [(0, node1)]
        minD[node1] = 0
        while heap:
            cost, node = heapq.heappop(heap)
            if cost != minD[node]:
                continue
            for outgoing, w in self.g[node]:
                ncost = cost + w
                if ncost < minD[outgoing]:
                    minD[outgoing] = ncost
                    heapq.heappush(heap, (ncost, outgoing))
        return minD[node2] if minD[node2] != inf else -1