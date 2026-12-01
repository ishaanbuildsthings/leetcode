class Solution:
    def mergeCharacters(self, s: str, k: int) -> str:
        arr = list(s)

        while True:
            # print(f'{arr=}')
            latest = defaultdict(lambda: -inf)

            earlyI = inf
            ending = None
            for i, c in enumerate(arr):
                prev = latest[c]
                dist = i - prev
                if dist <= k:
                    if i < earlyI:
                        earlyI = prev
                        ending = i
                latest[c] = i

            # print(f'{earlyI=} {ending=}')

            if ending is None:
                break
            arr.pop(ending)

        return ''.join(arr if arr else '')
                        
                