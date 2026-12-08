# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def treeQueries(self, root: TreeNode | None, queries: list[int]) -> list[int]:
        order = []
        tin = {}
        tout = {}
        depthsInOrder = []
        
        timer = 0
        def dfs(node, depth):
            if not node:
                return
            nonlocal timer
            # depths[node] = depth
            depthsInOrder.append(depth)
            order.append(node)
            tin[node.val] = timer
            timer += 1

            for child in [node.left, node.right]:
                dfs(child, depth + 1)
            
            tout[node.val] = timer
        
        dfs(root, 0)

        pfMax = []
        curr = -inf
        for v in depthsInOrder:
            curr = max(curr, v)
            pfMax.append(curr)
        
        suffMax = [-inf] * len(pfMax)
        curr = -inf
        for i in range(len(depthsInOrder) - 1, -1, -1):
            v = depthsInOrder[i]
            curr = max(curr, v)
            suffMax[i] = curr
        
        res = []

        for node in queries:
            l = tin[node]
            r = tout[node] - 1
            leftMax = pfMax[l - 1] if l - 1 >= 0 else 0
            rightMax = suffMax[r + 1] if r + 1 < len(suffMax) else 0
            nmax = max(leftMax, rightMax)
            res.append(nmax)
        
        return res


        

