class LockingTree:

    def __init__(self, parent: List[int]):
        self.locked = {} # maps a node to the user who locked it
        self.children = defaultdict(list)
        for i, p in enumerate(parent):
            self.children[p].append(i)
        self.parent = parent

    def lock(self, num: int, user: int) -> bool:
        if not num in self.locked:
            self.locked[num] = user
            return True
        return False

    def unlock(self, num: int, user: int) -> bool:
        if num in self.locked and self.locked[num] == user:
            del self.locked[num]
            return True
        return False

    def hasLockedChild(self, num):
        if num in self.locked:
            return True
        if not self.children[num]:
            return False
        return any(self.hasLockedChild(child) for child in self.children[num])

    # unlock curent node and descendants
    def unlockDescendants(self, num):
        if num in self.locked:
            del self.locked[num]
        if not self.children[num]:
            return
        for child in self.children[num]:
            self.unlockDescendants(child)

    # locked ancestor or current node
    def hasLockedAncestor(self, num):
        if num == -1:
            return False
        if num in self.locked:
            return True
        parent = self.parent[num]
        return self.hasLockedAncestor(parent)


    def upgrade(self, num: int, user: int) -> bool:
        # must be unlocked
        if num in self.locked:
            return False
        # no ancestor must be locked
        parent = self.parent[num]
        if self.hasLockedAncestor(parent):
            return False

        # must have one locked descendant
        oneLockedDescendant = any(self.hasLockedChild(child) for child in self.children[num])
        # oneLockedChild = any(child in self.locked for child in self.children[num])
        if not oneLockedDescendant:
            return False
        self.locked[num] = user
        for child in self.children[num]:
            self.unlockDescendants(child)

        return True



# Your LockingTree object will be instantiated and called as such:
# obj = LockingTree(parent)
# param_1 = obj.lock(num,user)
# param_2 = obj.unlock(num,user)
# param_3 = obj.upgrade(num,user)