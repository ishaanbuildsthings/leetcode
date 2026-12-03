class Solution:
    def minimumHealth(self, damage: List[int], armor: int) -> int:
        # can do in one pass
        lost = min(max(damage), armor)
        return sum(damage) - lost + 1