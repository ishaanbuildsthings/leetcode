class Solution:
    def sortArray(self, nums: list[int], pre: list[int], costArr: list[int]) -> int:

        # seen = set()
        # q = deque()
        # seen.add(tuple(nums))
        target = tuple(sorted(nums))
        # steps = 0

        # print(f'{target=}')

        minD = defaultdict(lambda : inf) # maps tup to min cost
        minD[tuple(nums)] = 0

        heap = [(0, tuple(nums))] # holds (cost, tup)
        while heap:
            cost, tup = heapq.heappop(heap)
            # print(f'popped tup: {tup}')
            if tup == target:
                return cost
            if cost != minD[tup]:
                continue
            for i in range(len(pre)):
                rev = pre[i]
                pf = tup[:rev][::-1]
                suff = tup[rev:]
                ntup = tuple(pf + suff)
                # print(f'{ntup=}')
                ncost = cost + costArr[i]
                if ncost >= minD[ntup]:
                    continue
                minD[ntup] = ncost
                heapq.heappush(heap, (ncost, ntup))


        return -1