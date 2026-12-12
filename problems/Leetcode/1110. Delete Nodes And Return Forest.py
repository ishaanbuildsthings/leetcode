# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def delNodes(self, root: Optional[TreeNode], to_delete: List[int]) -> List[TreeNode]:
        # can probably do in one dfs function
        
        delSet = set(to_delete)
        delSet.add(-1)
        parents = {}
        def dfs(node, parent):
            if not node:
                return
            parents[node] = parent
            dfs(node.left, node)
            dfs(node.right, node)
        d = TreeNode(-1)
        dfs(root, d)
        trimLeaves = []
        for nodeKey in parents:
            if parents[nodeKey].val in delSet and not nodeKey.val in delSet:
                trimLeaves.append(nodeKey)
        
        def trim(node):
            if not node:
                return
            if node.left and node.left.val in delSet:
                node.left = None
            if node.right and node.right.val in delSet:
                node.right = None
            trim(node.left)
            trim(node.right)
        
        for rt in trimLeaves:
            trim(rt)
        
        return trimLeaves
        
