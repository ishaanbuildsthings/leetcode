class Solution:
    def sortItems(self, n: int, m: int, groups: list[int], beforeItems: list[list[int]]) -> list[int]:
        groupIds = [None] * n
        nxtGroup = m
        for node in range(n):
            grp = groups[node]
            if grp != -1:
                groupIds[node] = grp
            else:
                groupIds[node] = nxtGroup
                nxtGroup += 1
        
        NUM_GROUPS = nxtGroup

        indeg = [0] * NUM_GROUPS # indegree for each group
        g = [[] for _ in range(NUM_GROUPS)]
        for afterNode in range(n):
            afterGroupId = groupIds[afterNode]
            for beforeNode in beforeItems[afterNode]:
                beforeGroupId = groupIds[beforeNode]
                if afterGroupId == beforeGroupId:
                    continue
                indeg[afterGroupId] += 1
                g[beforeGroupId].append(afterGroupId)
        

        zeroes = [groupId for groupId in range(NUM_GROUPS) if not indeg[groupId]]
        topo = []
        while zeroes:
            groupId = zeroes.pop()
            topo.append(groupId)
            for outgoing in g[groupId]:
                indeg[outgoing] -= 1
                if not indeg[outgoing]:
                    zeroes.append(outgoing)
        if len(topo) != NUM_GROUPS:
            return []
        print(topo)

        # within a group what is the topo ordering
        def processTopoForGroup(nodes):
            nodeset = set(nodes)
            beforeMp = defaultdict(list)
            for node in nodes:
                for beforeNode in beforeItems[node]:
                    if beforeNode not in nodeset:
                        continue
                    beforeMp[node].append(beforeNode)

            g = defaultdict(list)
            indeg = defaultdict(int)
            for node in beforeMp:
                for before in beforeMp[node]:
                    g[before].append(node)
                    indeg[node] += 1
            zeroes = []
            for node in nodes:
                if not indeg[node]:
                    zeroes.append(node)
            topo = []
            while zeroes:
                node = zeroes.pop()
                topo.append(node)
                for outgoing in g[node]:
                    indeg[outgoing] -= 1
                    if not indeg[outgoing]:
                        zeroes.append(outgoing)
            if len(topo) != len(nodes):
                return None
            return topo
        
        groupToNodes = defaultdict(list)
        noGroup = []
        for node in range(n):
            grp = groupIds[node]
            groupToNodes[grp].append(node)
        
        res = []
        for grp in topo:
            nodes = groupToNodes[grp]
            outcome = processTopoForGroup(nodes)
            if outcome is None:
                return []
            res.extend(outcome)
        
        return res


