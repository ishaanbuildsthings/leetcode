class Solution:
    def makeStringSorted(self, s: str) -> int:
        # prev permutation
        # find the first suffix that is not mono-increasing, so there is some smaller digit to its right
        # find the largest number that is smaller than it s[i], and on the right
        # swap those 2
        # reverse the suffix which makes it mono-decreasing

        MOD = 10**9 + 7
        fact = [1]
        for i in range(1, len(s) + 2):
            fact.append((i * fact[-1]) % MOD)
        
        n = len(s)
        invFact = [1] * (n + 1)
        invFact[n] = pow(fact[n], MOD - 2, MOD)
        for i in range(n, 0, -1):
            invFact[i - 1] = invFact[i] * i % MOD

        inv = [0] * (n + 1)
        inv[1] = 1
        for i in range(2, n + 1):
            inv[i] = (MOD - (MOD // i) * inv[MOD % i] % MOD) % MOD

        # seg tree over the value range 0...25, how many times do values in a range tl...tr occur? stores counts (order stat. fenwick tree)
        arr = [ord(x) - ord('a') for x in s]
        frq = Counter(arr) # how many times does each raw value occur
        uniq = 26
        tree = [0] * (4 * uniq)

        def agg(a, b):
            return a + b

        def pull(nodeI):
            tree[nodeI] = agg(tree[2*nodeI],tree[2*nodeI+1])

        def build(nodeI, tl, tr):
            if tl == tr:
                tree[nodeI] = frq[tl]
                return
            tm = (tl + tr) // 2
            build(2 * nodeI, tl, tm)
            build(2 * nodeI + 1, tm + 1, tr)
            pull(nodeI)
        build(1, 0, 25)
        

        

        
        def sumQuery(ql, qr):
            if ql > qr:
                return 0
            return _sumQuery(1, 0, 25, ql, qr)
        
        def _sumQuery(nodeI, tl, tr, ql, qr):
            # no overlap
            if tr < ql or qr < tl:
                return 0
            # fully inside
            if ql <= tl and qr >= tr:
                return tree[nodeI]
            
            tm = (tl + tr) // 2
            left = _sumQuery(2*nodeI, tl, tm, ql, qr)
            right = _sumQuery(2*nodeI+1, tm + 1, tr, ql, qr)
            return agg(left, right)
        
        def removeOcc(letter):
            v = ord(letter) - ord('a')
            _pointRemove(1, 0, 25, v)

        def _pointRemove(nodeI, tl, tr, qval):
            if tl == tr:
                tree[nodeI] -= 1
                return
            tm = (tl + tr) // 2
            if qval <= tm:
                _pointRemove(2*nodeI,tl,tm,qval)
            else:
                _pointRemove(2*nodeI+1,tm+1,tr,qval)
            pull(nodeI)
        
        denom = 1 # denominator of everything like a! * b! * c!
        for k, v in frq.items():
            denom *= invFact[v]
            denom %= MOD

        
        res = 0
        for i, v in enumerate(s):
            terms = n - i # remaining including this letter
            uniqueArrangements = (fact[terms] * denom) % MOD
            cntBelow = sumQuery(0, ord(v) - ord('a') - 1)
            finalWays = (uniqueArrangements * cntBelow * inv[terms]) % MOD
            res += finalWays
            res %= MOD
            denom = denom * frq[ord(v) - ord('a')] % MOD # 1/k! -> 1/(k-1)!
            frq[ord(v) - ord('a')] -= 1
            removeOcc(v)

        return res
            
            
