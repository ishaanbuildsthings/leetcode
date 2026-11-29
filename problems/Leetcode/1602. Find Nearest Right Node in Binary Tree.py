# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def findNearestRightNode(self, root: TreeNode, u: TreeNode) -> Optional[TreeNode]:
        q = deque()
        q.append(root)
        while q:
            length = len(q)
            for i in range(length):
                node = q.popleft()
                if node == u:
                    if i != length - 1:
                        return q.popleft()
                    return None
                if node.left:
                    q.append(node.left)
                if node.right:
                    q.append(node.right)