


import abc 
from abc import ABC, abstractmethod 
"""
This is the interface for the expression tree Node.
You should not remove it, and you can define some classes to implement it.
"""

class Node(ABC):
    @abstractmethod
    # define your fields here
    def evaluate(self) -> int:
        pass

class TreeNode(Node):
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right
    def evaluate(self) -> int:
        if self.left is None:
            return int(self.val)
        a = self.left.evaluate()
        b = self.right.evaluate()
        if self.val == '+':
            return a + b
        if self.val == '-':
            return a - b
        if self.val == '*':
            return a * b
        return int(a / b)


"""    
This is the TreeBuilder class.
You can treat it as the driver code that takes the postinfix input
and returns the expression tree representing it as a Node.
"""

class TreeBuilder(object):
    def buildTree(self, postfix: List[str]) -> 'Node':
        def build(l, r):
            if l == r:
                return TreeNode(postfix[l])
            need = 1
            i = r - 1
            while True:
                if postfix[i] in '+-*/':
                    need += 1
                else:
                    need -= 1
                if need == 0:
                    break
                i -= 1
            left = build(l, i - 1)
            right = build(i, r - 1)
            return TreeNode(postfix[r], left, right)

        return build(0, len(postfix) - 1)

            
		
"""
Your TreeBuilder object will be instantiated and called as such:
obj = TreeBuilder();
expTree = obj.buildTree(postfix);
ans = expTree.evaluate();
"""
        