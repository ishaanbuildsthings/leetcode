class Solution:
    def findIndices(self, nums: List[int], indexDifference: int, valueDifference: int) -> List[int]:
        minHeap = []
        maxHeap = []
        
        # edge case
        if indexDifference > len(nums):
            return [-1, -1]
        
        for i in range(indexDifference, len(nums)):
            minHeap.append([nums[i], i])
            maxHeap.append([-1 * nums[i], i])
        heapq.heapify(minHeap)
        heapq.heapify(maxHeap)
        # print(f'smallest {minHeap[0]}, largest {-1 * maxHeap[0]}')
        
        lazyMin = set() # stores stringified tuples
        lazyMax = set()
        
        for i in range(len(nums)):
            num = nums[i]
            # print(f'num is {num}')
            if len(minHeap):
                while minHeap and json.dumps(minHeap[0]) in lazyMin:
                    lazyMin.remove(json.dumps(minHeap[0]))
                    heapq.heappop(minHeap)
                    
                if len(minHeap):
                    
                    [smallestVal, smallestIndex] = minHeap[0]
                    # print(f'smallest val is {smallestVal}, smallest index is {smallestIndex}')

                    while maxHeap and json.dumps(maxHeap[0]) in lazyMax:
                        lazyMax.remove(json.dumps(maxHeap[0]))
                        heapq.heappop(maxHeap)
                    [largestVal, largestIndex] = maxHeap[0]
                    largestVal *= -1

                    # print(f'largest val is {largestVal}, largest index is {largestIndex}')
                    if abs(num - smallestVal) >= valueDifference:
                        return [i, smallestIndex]
                    if abs(num - largestVal) >= valueDifference:
                        return [i, largestIndex]

            # as we iterate, remove from the AVL on the right, add to the left
            rightIndex = i + indexDifference
            if rightIndex < len(nums):
                # if json.dumps([nums[rightIndex], rightIndex]) == json.dumps([42, 9]):
                    # print(f'found, i is {i}')
                lazyMin.add(json.dumps([nums[rightIndex], rightIndex]))
                lazyMax.add(json.dumps([-1 * nums[rightIndex], rightIndex]))
            leftIndex = i - indexDifference
            if leftIndex >= 0:
                heapq.heappush(minHeap, [nums[leftIndex], leftIndex])
                heapq.heappush(maxHeap, [-1 * nums[leftIndex], leftIndex])
        
        return [-1, -1]