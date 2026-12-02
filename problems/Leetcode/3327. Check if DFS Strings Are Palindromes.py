# Works only on lowercase letters strings, because the logic for getting the coefficient of a hash value is baked into the class.
class PalindromeHashing:
    # List of good prime numbers for hashing, will choose randomly if not provided
    GOOD_MODS = [1000000007, 1000000009, 998244353, 999999937, 999999929,
                 999999893, 999999797, 999999761, 999999757, 999999751,
                 999999739, 999999733, 999999721, 999999697, 999999691,
                 999999679, 999999673, 999999661, 999999649, 999999637,
                 999999631, 999999587, 999999599, 999999577, 999999563,
                 999999527, 999999519, 999999503, 999999491, 999999487]

    # O(n) time
    # Base is ideally prime, and bigger than ord(some character) since we don't necessarily use 'a'->1, the base values can be big, so `base` needs to be big enough to not have collisions
    def __init__(self, string: str, base: int = 911, mod: int = None):
        self.initialString = string # We don't modify the string as we add characters since it's slow
        self.currentLength = len(string) # But we do track the length of the current string being hashed
        self.base = base
        self.mod = mod if mod is not None else random.choice(self.GOOD_MODS)
        self.prefixHashes = self._buildPrefixHashes(string) # O(n) time
        self.reversePrefixHashes = self._buildReversePrefixHashes(string) # O(n) time
        self.basePow = self._precomputeBasePowers(len(string)) # O(n) time

    # Builds the prefix hashes of the string, prefixHashes[i] is for string[:i], so prefixHashes[0] is for the empty string
    # O(n) time
    def _buildPrefixHashes(self, inputString: str):
        prefixHashes = [0] * (len(inputString) + 1)
        for i in range(1, len(inputString) + 1):
            prefixHashes[i] = (prefixHashes[i - 1] * self.base + ord(inputString[i - 1])) % self.mod
        return prefixHashes

    # Builds the prefix hashes of the reversed string, so reversedPrefixHashes[2] is the hash of the first two character prefix, but that prefix is reversed. reversedPrefixHashes[0] is for the empty string
    # string = 'abc', reverse prefixes are 'a', 'ba', 'cba'
    # O(n) time
    def _buildReversePrefixHashes(self, inputString: str):
        reversePrefixHashes = [0] * (len(inputString) + 1)
        for i in range(1, len(inputString) + 1):
            reversePrefixHashes[i] = (reversePrefixHashes[i - 1] * self.base + ord(inputString[-i])) % self.mod
        return reversePrefixHashes

    # Precompute powers of base, so base^0 % MOD, base^1 % MOD, base^2 % MOD, ...
    # O(n) time
    def _precomputeBasePowers(self, length: int):
        basePow = [1] * (length + 1)
        for i in range(1, length + 1):
            basePow[i] = (basePow[i - 1] * self.base) % self.mod
        return basePow

    # Gets the hash of a substring string[left:right] using math
    # O(1) time
    def getHashForSubstring(self, left: int, right: int) -> int:
        return (self.prefixHashes[right + 1] - self.prefixHashes[left] * self.basePow[right - left + 1]) % self.mod

    # Gets the hash of a reversed section of the string, uses the original string indices
    # O(1) time
    def getHashForReversedSubstring(self, originalStringLeft: int, originalStringRight: int) -> int:
        left = self.currentLength - originalStringRight - 1
        right = self.currentLength - originalStringLeft
        return (self.reversePrefixHashes[right] - self.reversePrefixHashes[left] * self.basePow[right - left]) % self.mod

    # O(1) time
    def isPalindrome(self, left: int, right: int) -> bool:
        return self.getHashForSubstring(left, right) == self.getHashForReversedSubstring(left, right)

    # Gets the hash of a string
    # O(n) time
    def hash(self, s: str) -> int:
        res = 0
        for c in s:
            coefficient = ord(c)
            res = (res * self.base + coefficient) % self.mod
        return res

    # Adds a character to the end of the string and updates hashes
    # O(1) time
    def addChar(self, c: str):
        self.currentLength += 1
        if self.currentLength > len(self.initialString):
            if self.currentLength > len(self.basePow):
                self.basePow.append((self.basePow[-1] * self.base) % self.mod)
        self.prefixHashes.append((self.prefixHashes[-1] * self.base + ord(c)) % self.mod)
        self.reversePrefixHashes.append((self.reversePrefixHashes[-1] * self.base + ord(c)) % self.mod)

    # Removes the last character from the string and updates hashes
    # O(1) time
    def popChar(self):
        if self.currentLength == 0:
            return
        self.currentLength -= 1
        self.prefixHashes.pop()
        self.reversePrefixHashes.pop()



class Solution:
    def findAnswer(self, parent: List[int], s: str) -> List[bool]:
        # s='abcdef'
        children = defaultdict(list)
        for i in range(len(parent)):
            par = parent[i]
            child = i
            if par != -1:
                children[par].append(child)
        for key in children:
            children[key].sort()
            
        letters = [] # the string representing our serialization
        
        rootToPos = {}
       
        def postorder(node):
            for i in range(len(children[node])):
                postorder(children[node][i])
            letters.append(s[node])
            rootToPos[node] = len(letters) - 1
        postorder(0)
        
        posToNode = {
            rootToPos[key] : key for key in rootToPos
        }
        
        lettersStr = ''.join(letters)
        print(lettersStr)
        
        @cache
        def size(node):
            return 1 + sum(size(child) for child in children[node])
                
        h = PalindromeHashing(lettersStr, 26, 10**9 + 7)
        
        res = [None] * len(lettersStr)
        for i in range(len(lettersStr)):
            node = posToNode[i]
            sz = size(node)
            r = i
            l = r - sz + 1
            res[node] = h.isPalindrome(l, r)
        return res
        
        


























# class Solution:
#     def findAnswer(self, parent: List[int], s: str) -> List[bool]:
#         n = len(parent)
#         MOD = 10**9 + 7
#         BASE = 911
#         # 911^i % MOD
#         baseModPow = [1]
#         for i in range(1, n):
#             baseModPow.append((baseModPow[-1] * BASE) % MOD)

#         children = defaultdict(list)
#         for i in range(n):
#             par = parent[i]
#             child = i
#             if par != -1:
#                 children[par].append(child)
#         for key in children:
#             children[key].sort()
            
#         res = [False] * n

#         # returns (length, forward hash of subtree postorder string, reverse hash)
#         def dfs(node):
#             c = s[node]
#             if not children[node]:
#                 res[node]=True
#                 return (1, ord(c), ord(c))
            
#             forwardHash = 0
#             revHash = 0
#             currLength = 0
#             for child in children[node]:
#                 childLength, childForwardHash, childRevHash = dfs(child)
#                 forwardHash *= baseModPow[childLength]
#                 forwardHash += childForwardHash
#                 revHash += childRevHash * baseModPow[currLength]
#                 currLength += childLength
#             forwardHash *= BASE
#             forwardHash += ord(c)
#             forwardHash %= MOD
#             revHash += ord(c) * baseModPow[currLength]
#             revHash %= MOD
#             res[node] = forwardHash == revHash
#             return (currLength + 1, forwardHash, revHash)
#         dfs(0)
#         return res

# #        f
# #   ab     cde


# #   ab cde f

# #   f edc ba

