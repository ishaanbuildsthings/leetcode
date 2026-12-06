class Solution:
    def minimumTimeRequired(self, jobs: List[int], k: int) -> int:
        res = inf
        buckets = [0] * k
        def dfs(i):
            nonlocal res
            if i == len(jobs):
                res = min(res, max(buckets))
                return
            seenSizes = set()
            for j in range(len(buckets)):
                bucket = buckets[j]
                if bucket in seenSizes:
                    continue
                seenSizes.add(bucket)
                if bucket + jobs[i] >= res:
                    continue
                buckets[j] += jobs[i]
                dfs(i + 1)
                buckets[j] -= jobs[i]
        dfs(0)
        return res