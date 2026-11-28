class Solution:
    def maxWeight(self, n: int, edges: List[List[int]], k: int, t: int) -> int:
        adj = defaultdict(list)
        wt = {} # maps (a, b) -> w
        for a, b, w in edges:
            adj[a].append(b)
            wt[(a, b)] = w
        
        # # 300=k in path, 300=n is curr node, total weight = 600
        
        # @cache
        # def dp(node, edgesUsed, currWeight):
        #     if currWeight >= t:
        #         return -inf
        #     if edgesUsed == k:
        #         return currWeight
        #     resHere = -inf
        #     for child in adj[node]:
        #         wtThere = wt[(node, child)]
        #         newWeight = currWeight + wtThere
        #         newEdgesUsed = edgesUsed + 1
        #         resHere = max(resHere, dp(child, newEdgesUsed, newWeight))
        #     return resHere
        
        # ans = -inf
        # for node in range(n):
        #     ans = max(ans, dp(node, 0, 0))
        # dp.cache_clear()
        # return ans if ans != -inf else -1

        maskPruner = (1 << t) - 1
        # stores a bitmask of all the total edge weights usable (<= t)
        @cache
        def dp(node, currEdgesUsed):
            if currEdgesUsed == k:
                return 1 # only a weight of 0 is doable
            doableHere = 0 # mask
            for adjNode in adj[node]:
                w = wt[(node, adjNode)]
                adjMask = dp(adjNode, currEdgesUsed + 1)
                # shift all reachable sums up by w, then drop anything >= t
                shifted = (adjMask << w) & maskPruner
                doableHere |= shifted
            return doableHere
        
        # n * t * t / w

        # E*t + n*t^2/w + n*k*t/w time
        res = -inf
        for startNode in range(n):
            m = dp(startNode, 0)
            for offset in range(t):
                if (m >> offset) & 1:
                    res = max(res, offset)
        return res if res != -inf else -1

             