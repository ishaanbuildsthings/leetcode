class Solution:
    def getWordsInLongestSubsequence(self, words: List[str], groups: List[int]) -> List[str]:       
        # the dp state stores a tuple of information, the first part in the tuple is:
        # length of longest subsequence assuming we took the word at `lastIndexTaken` (that doesn't count as part of the length)
        # the second part is:
        # the optimal next index we would go to, to form such subsequence

        @cache
        def dp(lastIndexTaken):
            if lastIndexTaken == -1: # edge case, when we start off our dp
                lastGroup = None
                lastWord = ''
            else:
                lastGroup = groups[lastIndexTaken]
                lastWord = words[lastIndexTaken]

            longestSubsequenceLength  = 0 # the longest length subsequence
            bestNextIndexToTake = None
            
            # iterate through all future words, seeing what happens if we take that word next
            for nextIndex in range(lastIndexTaken + 1, len(words)):
                group = groups[nextIndex]
                word = words[nextIndex]
            
                canTakeThisWord = True
                # we cannot take this word if its the same group
                if group == lastGroup:
                    canTakeThisWord = False
                # we cannot take this word if they're different lengths
                if len(word) != len(lastWord):
                    canTakeThisWord = False
                # we cannot take this word if it has a non-1 hamming distance
                hammingDistance = 0
                for i in range(min(len(lastWord), len(word))):
                    if lastWord[i] != word[i]:
                        hammingDistance += 1
                if hammingDistance != 1:
                    canTakeThisWord = False
                # override, we can take any word if the last index was -1 (meaning we haven't taken a word yet)
                if lastIndexTaken == -1:
                    canTakeThisWord = True
                
                if not canTakeThisWord:
                    continue

                # if we can take this word, determine the length of the subsequence
                lengthIfTakeThisWord, _ = dp(nextIndex)
                lengthIfTakeThisWord += 1
                if lengthIfTakeThisWord > longestSubsequenceLength:
                    longestSubsequenceLength = lengthIfTakeThisWord
                    bestNextIndexToTake = nextIndex
            return [longestSubsequenceLength, bestNextIndexToTake]
        
        result = []
        # we know the answer assuming we took the -1st indexed element, DFS through the next pointers
        def dfs(i):
            # base case, we reached the end / no more words to add
            nonlocal result
            bestNextIndexAssumingWeAlreadyTookI = dp(i)[1]
            if bestNextIndexAssumingWeAlreadyTookI == None:
                return
            result.append(words[bestNextIndexAssumingWeAlreadyTookI])
            dfs(bestNextIndexAssumingWeAlreadyTookI)
        
        dfs(-1)

        return result
            



        

        # @cache
        # def dp(i, lastIndexTaken):
        #     # base case
        #     if i == len(words):
        #         return []
            
        #     if lastIndexTaken > -1:
        #         lastWord = words[lastIndexTaken]
        #         lastGroupTaken = groups[lastIndexTaken]
        #     else:
        #         lastWord = '%' # trick value
        #         lastGroupTaken = -1
            
        #     group = groups[i]
        #     word = words[i]
            
        #     canTakeWord = True
        #     hamming = 0
        #     if len(word) != len(lastWord) and lastWord != '%':
        #         canTakeWord = False
        #     if canTakeWord:
        #         for j in range(len(lastWord)):
        #             if lastWord[j] != word[j]:
        #                 hamming += 1
        #     if hamming != 1:
        #         canTakeWord = False
        #     if lastGroupTaken == group:
        #         canTakeWord = False
        #     if canTakeWord:
        #         ifTake = [word] + [*dp(i + 1, i)]
        #     else:
        #         ifTake = []
            
        #     ifSkip = dp(i + 1, lastIndexTaken)
            
        #     if len(ifTake) > len(ifSkip):
        #         return ifTake
        #     return ifSkip
    
        # return dp(0, -1)


                
            
            