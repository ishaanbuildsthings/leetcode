class ProductOfNumbers:

    def __init__(self):
        self.pf = []

    def add(self, num: int) -> None:
        if num == 0:
            self.pf = []
            return
        if not self.pf:
            self.pf.append(num)
        else:
            self.pf.append(num * self.pf[-1])

        

    def getProduct(self, k: int) -> int:
        if len(self.pf) < k:
            return 0
        rightProduct = self.pf[-1]
        leftEdge = len(self.pf) - k # 1 2 3 4 5 6
        divEdge = leftEdge - 1
        if divEdge == -1:
            return rightProduct
        return rightProduct // self.pf[divEdge]


        # 3 0 0 0 0
        


# Your ProductOfNumbers object will be instantiated and called as such:
# obj = ProductOfNumbers()
# obj.add(num)
# param_2 = obj.getProduct(k)