class FirstUnique:

    def __init__(self, nums: List[int]):
        self.validUniques = deque()
        self.c = Counter(nums) # can probably replace with a set
        for num in nums:
            if self.c[num] == 1:
                self.validUniques.append(num)

    def showFirstUnique(self) -> int:
        while self.validUniques and self.c[self.validUniques[0]] > 1:
            self.validUniques.popleft()
        return -1 if not self.validUniques else self.validUniques[0]
    
    def add(self, value: int) -> None:
        self.c[value] += 1
        if self.c[value] == 1:
            self.validUniques.append(value)


# Your FirstUnique object will be instantiated and called as such:
# obj = FirstUnique(nums)
# param_1 = obj.showFirstUnique()
# obj.add(value)