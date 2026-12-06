# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/union-find/compress/template.py
# @operations: areUnioned elementsInGroup find groups largestSize numComponents roots size sizes unite
# @data-structure-type: dsu
# @complexities:
#   areUnioned: α(N) amortized
#   elementsInGroup: N
#   find: α(N) amortized
#   groups: N
#   largestSize: 1
#   numComponents: 1
#   roots: N
#   size: α(N) amortized
#   sizes: N*log(N)
#   unite: α(N) amortized
#   build: N
# @memory:
#   layout: none
#   node: par[1*N] sz[1*N]
#   tags: none
#   other: vals[1*N]

# dsu = DSU(vals)
# vals: the elements (any values: numbers, strings, tuples, ...); everything works on their indices 0..n-1


class DSU:
    # O(n), every element starts in its own component
    def __init__(self, vals):
        self.vals = list(vals)
        n = len(self.vals)
        self.par = list(range(n))
        self.sz = [1] * n
        self.comps = n
        self.mx = 1 if n else 0

    # O(α(n)) amortized, effectively O(1): index of the representative of i's component
    def find(self, i):
        par = self.par
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i

    # O(α(n)) amortized, merges the two components, False if i and j were already together
    def unite(self, i, j):
        i, j = self.find(i), self.find(j)
        if i == j:
            return False
        if self.sz[i] < self.sz[j]:
            i, j = j, i
        self.par[j] = i
        self.sz[i] += self.sz[j]
        self.comps -= 1
        if self.sz[i] > self.mx:
            self.mx = self.sz[i]
        return True

    # O(α(n)) amortized, True if i and j are in the same component
    def areUnioned(self, i, j):
        return self.find(i) == self.find(j)

    # O(α(n)) amortized, how many elements are in i's component
    def size(self, i):
        return self.sz[self.find(i)]

    # O(1), how many components exist right now
    def numComponents(self):
        return self.comps

    # O(1), size of the biggest component, maintained in unite
    def largestSize(self):
        return self.mx

    # O(n), one index per component: the representative each member's find returns
    def roots(self):
        return [i for i in range(len(self.par)) if self.par[i] == i]

    # O(n log n), the sizes of all components, biggest first, e.g. [4, 2, 1]
    def sizes(self):
        return sorted((self.sz[i] for i in range(len(self.par)) if self.par[i] == i), reverse=True)

    # O(n), one list of values per component (no empty lists), e.g. vals [10, 20, 30, 40] with 0-2 and 1-3
    # united -> [[10, 30], [20, 40]]; components ordered by their smallest index, values in index order
    def groups(self):
        n = len(self.par)
        slot = [-1] * n  # slot[rt] = where root rt's list sits in groupsArr
        groupsArr = []
        for i in range(n):
            rt = self.find(i)
            if slot[rt] == -1:
                slot[rt] = len(groupsArr)
                groupsArr.append([])
            groupsArr[slot[rt]].append(self.vals[i])
        return groupsArr

    # O(n), the values of every element sitting in the same group as index i
    def elementsInGroup(self, i):
        rt = self.find(i)
        return [self.vals[j] for j in range(len(self.par)) if self.find(j) == rt]


class Solution:
    def minOperations(self, nums: list[int]) -> int:
        uniq = sorted(set(nums)) # maps index to val
        valToI = {}
        for i, v in enumerate(uniq):
            valToI[v] = i

        dsu = DSU(uniq[:])
        for i in range(len(nums)):
            right = len(nums) - i - 1
            # print(f'{i=} {right=}')
            if right <= i:
                break
            valLeft = nums[i]
            valRight = nums[right]
            if valLeft == valRight:
                continue
            iLeft = valToI[valLeft]
            iRight = valToI[valRight]
            # print(f'uniting...')
            dsu.unite(iLeft, iRight)


        # print(f'running')
        # print(dsu.numComponents

        groups = dsu.groups()
        # print(groups)

        res = 0
        for g in groups:
            res += len(g) - 1

        return res
    

        # every component size contributed c-1
        
            
        