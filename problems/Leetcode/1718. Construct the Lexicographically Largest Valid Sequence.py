class Solution:
    def constructDistancedSequence(self, n: int) -> List[int]:
        bucket = [None] * (2*n - 1)
        res = None
        def backtrack(i):
            nonlocal res

            if res:
                return
            if i == len(bucket):
                res = bucket[:]
                return
            if bucket[i] is not None:
                backtrack(i + 1)
                return
            
            for number in range(n, 0, -1):
                if number in bucket:
                    continue
                if number == 1:
                    bucket[i] = 1
                    backtrack(i + 1)
                    bucket[i] = None
                else:
                    rightEdge = i + number
                    if rightEdge >= len(bucket):
                        continue
                    if bucket[rightEdge] is not None:
                        continue
                    bucket[i] = number
                    bucket[rightEdge] = number
                    backtrack(i + 1)
                    bucket[i] = None
                    bucket[rightEdge] = None

        backtrack(0)

        return res