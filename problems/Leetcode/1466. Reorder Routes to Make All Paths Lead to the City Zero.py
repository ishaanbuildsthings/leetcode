class Solution:
    def minReorder(self, n: int, connections: List[List[int]]) -> int:
        adjList = defaultdict(list)
        edgeSet = set(tuple(edge) for edge in connections)
        for a, b in connections:
            adjList[a].append(b)
            adjList[b].append(a)
        
        def dfs(node, parent):
            resThis = 0
            for adj in adjList[node]:
                if adj == parent:
                    continue
                if (node, adj) in edgeSet:
                    resThis += 1
                resThis += dfs(adj, node)
            return resThis
        
        return dfs(0, -1)



