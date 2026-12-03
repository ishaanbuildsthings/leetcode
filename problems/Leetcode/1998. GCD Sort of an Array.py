def sieveSpf(n):
    smallestPrimeFactor = [0] * (n + 1)
    smallestPrimeFactor[1] = 1
    for i in range(2, n + 1):
        if smallestPrimeFactor[i] == 0:
            smallestPrimeFactor[i] = i
            for j in range(i * i, n + 1, i):
                if j < len(smallestPrimeFactor) and smallestPrimeFactor[j] == 0:
                    smallestPrimeFactor[j] = i
    return smallestPrimeFactor

def factorize(x, smallestPrimeFactor):
    factors = []
    while x != 1:
        factors.append(smallestPrimeFactor[x])
        x = x // smallestPrimeFactor[x]
    return factors

def generatePrimeFactorsArray(n):
    smallestPrimeFactor = sieveSpf(n)
    primeFactorsArray = [[] for _ in range(n + 1)]
    primeFactorsArray[1] = []
    for number in range(2, n + 1):
        primeFactorsArray[number] = factorize(number, smallestPrimeFactor)
    return primeFactorsArray

def factorizeUnique(x, smallestPrimeFactor):
    factors = set()
    while x != 1:
        factors.add(smallestPrimeFactor[x])
        x = x // smallestPrimeFactor[x]
    return factors

def generatePrimeFactorsSet(n):
    smallestPrimeFactor = sieveSpf(n)
    primeFactorsSetArray = [set() for _ in range(n + 1)]
    primeFactorsSetArray[1] = set()
    for number in range(2, n + 1):
        primeFactorsSetArray[number] = factorizeUnique(number, smallestPrimeFactor)
    return primeFactorsSetArray

numToFacs = generatePrimeFactorsSet(10**5 + 1)

# TEMPLATE
# unions by depth

class DSU:
    def __init__(self, nodes):
        self.parents = {} # maps a node to SOME parent, depends on the current amount of path compression, doesn't always map directly to the representative parent, may need to follow a chain
        self.depths = {} # maps the representative parent to its depth
        for node in nodes:
            self.parents[node] = node
            self.depths[node] = 1

    # finds the representative parent for a node and path compresses
    # def _find(self, node):
    # TODO: check path compression applies to everything
    #     while self.parents[node] != node:
    #         parent = self.parents[node]
    #         doubleParent = self.parents[parent]
    #         self.parents[node] = doubleParent
    #         node = doubleParent
    #     return node
    def _find(self, node):
      if self.parents[node] != node:
          self.parents[node] = self._find(self.parents[node])
      return self.parents[node]

    # unions two nodes, returns true/false inf successful
    def union(self, a, b):
        aRepParent = self._find(a)
        bRepParent = self._find(b)
        # if they are the same, they are already unioned
        if aRepParent == bRepParent:
            return False

        aDepth = self.depths[aRepParent]
        bDepth = self.depths[bRepParent]
        # bring a under b
        if aDepth < bDepth:
            self.parents[aRepParent] = bRepParent
            del self.depths[aRepParent]
        elif bDepth < aDepth:
            self.parents[bRepParent] = aRepParent
            del self.depths[bRepParent]
        else:
            self.parents[aRepParent] = bRepParent
            del self.depths[aRepParent]
            self.depths[bRepParent] += 1
        return True

    def areUnioned(self, a, b):
        return self._find(a) == self._find(b)

    def uniqueComponents(self):
        return len(self.depths)

class Solution:
    def gcdSort(self, nums: List[int]) -> bool:
        presentFactorsToIndcies = defaultdict(list)
        for i in range(len(nums)):
            num = nums[i]
            for fac in numToFacs[num]:
                presentFactorsToIndcies[fac].append(i)
        print(presentFactorsToIndcies)

        nodes = [i for i in range(len(nums))]
        dsu = DSU(nodes)
        for presentFactor in presentFactorsToIndcies:
            for idx in presentFactorsToIndcies[presentFactor]:
                dsu.union(idx, presentFactorsToIndcies[presentFactor][0])
        
        desired = sorted([num, i] for i, num in enumerate(nums))
        for i in range(len(nums)):
            if dsu._find(i) == dsu._find(desired[i][1]):
                continue
            return False

        return True