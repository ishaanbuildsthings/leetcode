class Solution:
    def smallestStringWithSwaps(self, s: str, pairs: List[List[int]]) -> str:
        
        seen = set()
        adjMap = defaultdict(list)
        for a, b in pairs:
            adjMap[a].append(b)
            adjMap[b].append(a)

        def dfs(node, component):
            for adj in adjMap[node]:
                if adj in seen:
                    continue
                seen.add(adj)
                component.append(adj)
                dfs(adj, component)
        
        components = []
        for node in range(len(s)):
            if node in seen:
                continue
            compHere = [node]
            seen.add(node)
            dfs(node, compHere)
            components.append(compHere)
        
        resArr = [None] * len(s)

        for comp in components:
            comp.sort()
            letters = []
            for index in comp:
                letters.append(s[index])
            letters.sort()
            for i in range(len(letters)):
                resArr[comp[i]] = letters[i]
        
        return ''.join(resArr)

