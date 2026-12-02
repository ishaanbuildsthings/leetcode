# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def kthLargestPerfectSubtree(self, root: Optional[TreeNode], k: int) -> int:
        sizes = []
        
        def dfs(node):
            # base case
            if not node:
                # print(f'base case, null, ret true and 0 size')
                return [True, 0]
            if not node.left and not node.right:
                # print(f'base case, leaf node, ret true and 1')
                sizes.append(1)
                return [True, 1]
            # print(f'dfs called on node={node.val}')


            
            leftIsPerfect, leftNodes = dfs(node.left)
            rightIsPerfect, rightNodes = dfs(node.right)
            # print(f'left nodes: {leftNodes}, right nodes: {rightNodes}')
            isPerfect = leftIsPerfect and rightIsPerfect
            # print(f'is perfect: {isPerfect} for node: {node.val}')
            size = leftNodes + rightNodes + 1
            # print(f'and size: {size}')
            if isPerfect and leftNodes == rightNodes:
                sizes.append(size)
            return [isPerfect and leftNodes == rightNodes, size]
        dfs(root)
        # print(f'sizes: {sizes}')
        if len(sizes) < k:
            return -1
        return sorted(sizes,reverse=True)[k - 1]
            
            