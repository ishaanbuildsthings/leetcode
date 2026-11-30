class Solution:
    def minSplitMerge(self, nums1: List[int], nums2: List[int]) -> int:
        # 720 perms

        # can choose 36 for each perm and relocate in 6 places

        # each perm has ~2000 options

        q = deque()
        q.append(tuple(nums1))
        t2 = tuple(nums2)
        print(q)
        steps = 0
        seen = set()
        seen.add(tuple(nums1))
        while q:
            length = len(q)
            for _ in range(length):
                state = q.popleft()
                # print(f'popping state: {state}')
                if state == t2:
                    return steps
                for l in range(len(state)):
                    for r in range(l, len(state)):
                        removed = state[l:r+1]
                        left = state[:l]
                        right = state[r+1:]
                        # print(f'left is: {left}')
                        # print(f'right is: {right}')
                        # print(f'removed is: {removed}')
                        comb = left + right
                        for i in range(len(comb) + 1):
                            nt = comb[:i] + removed + comb[i:]
                            if nt in seen:
                                continue
                            q.append(nt)
                            seen.add(nt)
                        



            steps += 1
            