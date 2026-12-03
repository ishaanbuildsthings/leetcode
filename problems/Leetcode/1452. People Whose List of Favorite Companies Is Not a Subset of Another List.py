class Solution:
    def peopleIndexes(self, favoriteCompanies: List[List[str]]) -> List[int]:
        allCompanies = set()
        for person in favoriteCompanies:
            for company in person:
                allCompanies.add(company)
        companyToIdx = {
            c : i for i, c in enumerate(list(allCompanies))
        }
        personIndexToBitset = {}
        for index, person in enumerate(favoriteCompanies):
            bitset = 0
            for company in person:
                idx = companyToIdx[company]
                bitset |= (1 << idx)
            personIndexToBitset[index] = bitset
        
        res = []
        for personIndex1 in range(len(favoriteCompanies)):
            bitset1 = personIndexToBitset[personIndex1]
            isASubset = False
            for personIndex2 in range(len(favoriteCompanies)):
                if personIndex1 == personIndex2:
                    continue
                bitset2 = personIndexToBitset[personIndex2]
                if bitset1 & bitset2 == bitset1:
                    isASubset = True
                    break
            if not isASubset:
                res.append(personIndex1)
        
        return res
                
        