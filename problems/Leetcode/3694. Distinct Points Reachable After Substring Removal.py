class Solution:
    def distinctPoints(self, s: str, k: int) -> int:
        seen = set() # holds (x, y)

        @cache
        def pref(i, c):
            if i == -1:
                return 0
            res = 0
            if s[i] == c:
                res += 1
            return res + pref(i - 1, c)

        def query(l, r, c):
            two = pref(r, c)
            one = pref(l - 1, c) if l else 0
            return two - one

        uu = sum(c == 'U' for c in s)
        ll = sum(c == 'L' for c in s)
        dd = sum(c == 'D' for c in s)
        rr = sum(c == 'R' for c in s)

        for left in range(len(s)):
            right = left + k - 1
            if right >= len(s):
                break
            u = query(left, right, 'U')
            l = query(left, right, 'L')
            r = query(left, right, 'R')
            d = query(left, right, 'D')
            nu = uu - u
            nl = ll - l
            nr = rr - r
            nd = dd - d
            up = nu - nd
            right = nr - nl
            seen.add((up, right))
        pref.cache_clear()
        return len(seen)
            
            
            