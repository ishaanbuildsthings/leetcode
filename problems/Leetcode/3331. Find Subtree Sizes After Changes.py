class Solution:
    def findSubtreeSizes(self, parent: List[int], s: str) -> List[int]:
        children = defaultdict(list)
        for node in range(len(parent)):
            children[parent[node]].append(node)
        
        @cache
        def closestAncestorGTEWithMatch(node, char):
            if node == -1:
                return None
            if s[node] == char:
                return node
            return closestAncestorGTEWithMatch(parent[node], char)
        
        
        
        res = [0] * len(s)
        # returns trimmed size, and cut mapping of children
        def dfs(node):
            if not children[node]:
                res[node] = 1
                return (1, Counter())
            
            sizeHere = 1
            cutsHere = Counter()
            for child in children[node]:
                cSize, cCuts = dfs(child)
                
                sizeHere += cCuts[s[node]] # add child trimmings to my letter
                cCuts[s[node]] = 0
                # carry more cutlings
                for key in cCuts:
                    cutsHere[key] += cCuts[key]
                    
                # dont cut child
                if s[child] == s[node]:
                    sizeHere += cSize
                    continue
                
                # may need to cut
                if s[child] != s[node]:
                    closestParent = closestAncestorGTEWithMatch(node, s[child])
                    # dont need to cut this
                    if closestParent is None:
                        sizeHere += cSize
                    
                    # have a higher parent, we trim
                    else:
                        cutsHere[s[child]] += cSize
            
            res[node] = sizeHere
            return (sizeHere, cutsHere)
        
        dfs(0)
        return res
                        

            
                    
                

#         sizes = [1] * len(s)

#         def dfs(node):
#             print(f'dfs called on node={node}')
#             if not children[node]:
#                 print(f'leaf node!')
#                 print(f'size now 1: {sizes}')
#                 closestAncestor = closestAncestorGTEWithMatch(parent[node], s[node])
#                 print(F'closest ancestor: {closestAncestor}')
#                 if closestAncestor is not None:
#                     print(f'had ancestor, incrementing that by 1 since were moved')
#                     sizes[closestAncestor] += 1
#                     return 0
#                 else:
#                     print(f'no ancestor, parent will use my size of 1')
#                     return 1
            
#             print(f'not leaf node!')
#             sizeHere = sizes[node]
#             print(f'current size here: {sizeHere}')
#             for c in children[node]:
#                 print(f'child: {c}')
#                 childUsefulSize = dfs(c)
#                 sizeHere += childUsefulSize
            
#             sizes[node] = sizeHere
            
#             closestAncestor = closestAncestorGTEWithMatch(parent[node], s[node])
#             if closestAncestor is not None:
#                 sizes[closestAncestor] += sizeHere
#                 return 0
#             else:
#                 return sizeHere
        
#         dfs(0)
#         return sizes
                        
                                                  
                        
                        
                                                  
                        
                        
                    
                        
            
            