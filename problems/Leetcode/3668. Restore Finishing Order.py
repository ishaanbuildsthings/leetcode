class Solution:
    def recoverOrder(self, order: List[int], friends: List[int]) -> List[int]:
        t = []
        for v in friends:
            for i in range(len(order)):
                if order[i] == v:
                    t.append((i, v))
        t.sort()
        return [x[1] for x in t]