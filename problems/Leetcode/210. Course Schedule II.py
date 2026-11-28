class Solution:
    def findOrder(self, numCourses: int, prerequisites: List[List[int]]) -> List[int]:
        res = []
        pathSet = set()
        seen = set()

        children = defaultdict(list)
        hasPar = defaultdict(lambda: False)
        for par, child in prerequisites:
            children[par].append(child)
            hasPar[child] = True
        
        roots = []
        for node in range(numCourses):
            if not hasPar[node]:
                roots.append(node)

        hasCycle = False

        def dfs(node, pathSet):
            nonlocal hasCycle

            seen.add(node)
            pathSet.add(node)

            if hasCycle:
                return
            
            for child in children[node]:
                if child in pathSet:
                    hasCycle = True
                    return
                if not child in seen:
                    dfs(child, pathSet)
            
            res.append(node)
            pathSet.remove(node)
        
        for root in roots:
            if not root in seen:
                dfs(root, pathSet)
        
        if hasCycle:
            return []
        if len(seen) != numCourses:
            return []
        
        return res

        # 5 <-
        # V  |
        # 1->0
        # V  ^
        # 7--|

        # 2->6->4
        
