class Solution:
    def maxPoints(self, technique1: List[int], technique2: List[int], k: int) -> int:
        diff = [(technique1[i] - technique2[i], i) for i in range(len(technique1))]
        diff.sort(reverse=True)
        print(diff)

        score = 0

        banned = set()
        for i in range(k):
            _, index = diff[i]
            score += technique1[index]
            banned.add(index)

        for i in range(len(technique1)):
            if i in banned:
                continue
            score += max(technique1[i],technique2[i])

        return score