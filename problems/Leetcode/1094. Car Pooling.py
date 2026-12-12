class Solution:
    def carPooling(self, trips: List[List[int]], capacity: int) -> bool:
        # can use bucket sort since locations are limited, can just preprocess the leaving and joining like a sweep line

        drops = [] # heap that stores (location, # of people)
        curr = 0 # number of people in car
        trips.sort(key=lambda x: x[1])

        for numPax, fromLoc, toLoc in trips:
            while drops and drops[0][0] <= fromLoc:
                curr -= drops[0][1]
                heapq.heappop(drops)
            curr += numPax
            if curr > capacity:
                return False
            heapq.heappush(drops, (toLoc, numPax))
        return True