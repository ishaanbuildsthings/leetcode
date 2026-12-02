"""
# Definition for a Node.
class Node:
    def __init__(self, val, prev=None, next=None):
        self.val = val
        self.prev = prev
        self.next = next
"""
class Solution:
    def toArray(self, node: 'Optional[Node]') -> List[int]:
        curr = node
        while curr.prev is not None:
            curr = curr.prev
        
        res = []
        while curr:
            res.append(curr.val)
            curr = curr.next
        
        return res