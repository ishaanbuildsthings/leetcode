# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def getAllElements(self, root1: Optional[TreeNode], root2: Optional[TreeNode]) -> List[int]:
        def enumerate(node, arr):
            if not node:
                return
            enumerate(node.left, arr)
            arr.append(node.val)
            enumerate(node.right, arr)
        
        a1 = []
        enumerate(root1, a1)
        a2 = []
        enumerate(root2, a2)
        
        res = []
        i = j = 0
        while i < len(a1) and j < len(a2):
            if a1[i] <= a2[j]:
                res.append(a1[i])
                i += 1
                continue
            res.append(a2[j])
            j += 1
        while i < len(a1):
            res.append(a1[i])
            i += 1
        while j < len(a2):
            res.append(a2[j])
            j += 1
        return res