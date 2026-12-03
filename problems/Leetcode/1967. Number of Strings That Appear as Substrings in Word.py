class Solution:
    def numOfStrings(self, patterns: List[str], word: str) -> int:
        # did blindfolded, can be sped up with rolling hash
        return sum(
            pattern in word for pattern in patterns
        )
