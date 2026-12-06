# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def sumEvenGrandparent(self, root: TreeNode) -> int:
        res = 0
        def dfs(node,  isParentEven, isGrandparentEven):
            nonlocal res
            
            if not node:
                return
            if isGrandparentEven:
                res += node.val
            
            isEven = not node.val % 2
            
            dfs(node.left, isEven, isParentEven)
            dfs(node.right, isEven, isParentEven)
        
        dfs(root, False, False)
        
        return res