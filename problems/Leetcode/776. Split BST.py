# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def splitBST(self, root: Optional[TreeNode], target: int) -> List[Optional[TreeNode]]:
        def dfs(node):
            if not node:
                return [None, None]

            if node.val <= target:
                rl, rr = dfs(node.right)
                node.right = rl
                return [node, rr]
            
            ll, lr = dfs(node.left)
            node.left = lr
            return [ll, node]
        
        return dfs(root)
            
