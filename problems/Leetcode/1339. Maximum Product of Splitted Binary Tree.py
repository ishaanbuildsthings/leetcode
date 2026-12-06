# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def maxProduct(self, root: Optional[TreeNode]) -> int:
        @cache
        def tot(node):
            return 0 if not node else node.val + tot(node.left) + tot(node.right)
        res = 0
        MOD = 10**9 + 7
        def dfs(node):
            nonlocal res
            if not node:
                return
            res = max(res, (tot(root) - tot(node)) * tot(node))
            dfs(node.left)
            dfs(node.right)
        dfs(root)
        return res % MOD

