class Solution:
    def majorityFrequencyGroup(self, s: str) -> str:
        c = Counter(s)
        frqs = defaultdict(int)
        for k, v in c.items():
            frqs[v] += 1 # frequencies
        res = ''
        for frq in range(100, 0, -1):
            nr = ''
            for ch in 'abcdefghijklmnopqrstuvwxyz':
                if c[ch] == frq:
                    nr = nr + ch
            if len(nr) > len(res):
                res = nr

        return res
            
        # big = max(frqs.values())
        # res = ''
        # for ch in 'abcdefghijklmnopqrstuvwxyz':
        #     if c[ch] == big:
        #         res = res + ch
        # return res