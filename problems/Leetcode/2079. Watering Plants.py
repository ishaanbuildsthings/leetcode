class Solution:
    def wateringPlants(self, plants: List[int], capacity: int) -> int:
        water = capacity
        res = 1
        for i, v in enumerate(plants):
            if water < v:
                res -= 1 # undo
                res += 2 * i + 1
                water = capacity - v
                if i < len(plants) - 1:
                    res += 1
            else:
                water -= v
                if i < len(plants) - 1:
                    res += 1 # step to next
        return res