class Solution:
    def minAvailableDuration(self, slots1: List[List[int]], slots2: List[List[int]], duration: int) -> List[int]:
        diffs = defaultdict(int) # holds the availability diffs at that time
        for l, r in slots1:
            diffs[l] += 1
            diffs[r + 0.5] -= 1
        for l, r in slots2:
            diffs[l] += 1
            diffs[r + 0.5] -= 1
        
        events = [] # holds (time, diff)

        for time in diffs:
            diff = diffs[time]
            events.append((time, diff))
        
        events.sort()

        prevBothAvailable = None
        currAvailable = 0
        for time, diff in events:
            oldAvail = currAvailable
            currAvailable += diff

            # if we weren't at 2 available, but just reached 2, set a new start
            if oldAvail != 2 and currAvailable == 2:
                prevBothAvailable = time
            
            # if we were at a 2, but now aren't, see our width
            elif oldAvail == 2 and currAvailable != 2:
                width = time - prevBothAvailable - 0.5
                if width >= duration:
                    return [prevBothAvailable, prevBothAvailable + duration]
                prevBothAvailable = None
        
        return []
            

        

        # OPEN = 0
        # CLOSE = 1
        # events = []
        # for start, end in slots1:
        #     events.append([start, OPEN])
        #     events.append([end, CLOSE])
        # for start, end in slots2:
        #     events.append([start, OPEN])
        #     events.append([end, CLOSE])
        
        # events.sort()
        # avail = 0
        # startTime = 0

        # for start, command in events:
        #     if command == OPEN:
        #         startTime = start
        #         avail += 1
        #     elif command == CLOSE:
        #         if avail == 2:
        #             width = start - startTime
        #             if width >= duration:
        #                 return [startTime, startTime + duration]
        #         avail -= 1
        
        # return []

        # allTimes = set()
        # for tup in slots1:
        #     allTimes.add(tup[0])
        #     allTimes.add(tup[1])
        # for tup in slots2:
        #     allTimes.add(tup[0])
        #     allTimes.add(tup[1])

        # allTimesSorted = sorted(allTimes)

        # coordToCompressed = {
        #     time : i for i, time in enumerate(allTimesSorted)
        # }
        # compressedToCoord = {
        #     coordToCompressed[key] : key for key in coordToCompressed
        # }

        # print(f'coord to compressed: {coordToCompressed}')
        # print(f'compressed to coord: {compressedToCoord}')

        # sweep = [0] * ((len(allTimesSorted)) + 1)

        # print(f'init sweep: {sweep}')

        # for start, end in slots1:
        #     c1 = coordToCompressed[start]
        #     c2 = coordToCompressed[end]
        #     sweep[c1] += 1
        #     sweep[c2 + 1] -= 1
        
        # for start, end in slots2:
        #     c1 = coordToCompressed[start]
        #     c2 = coordToCompressed[end]
        #     sweep[c1] += 1
        #     sweep[c2 + 1] -= 1
        
        # print(f'sweep now: {sweep}')

        # # 0 10 15 50 60 70 120 140 210
        # #      ------   -------   -----
        # # ------     -----

        # # 0  1  2  3  4  5  6  7  8
        # # 1  2  2  1  2  2  1  1  1


        # # 10 12 17 21 50 60
        # # ----------------
        # #     ----  ----
        # # 1   2  2  

        # start = None
        # currAvailabilityWidth = 0
        # curr = 0 # current amount of available people
        # for i, val in enumerate(sweep):
        #     if i == len(sweep) - 1:
        #         break

        #     print('________')
        #     print(f'iter on sweep i={i} val={val}')
        #     nextCurr = curr + val
        #     print(f'curr: {curr}, next curr: {nextCurr}')
        #     priorCoord = compressedToCoord[i - 1] if i else 0
        #     print(f'prior coord: {priorCoord}')
        #     currentCoord = compressedToCoord[i]
        #     print(f'current coord: {currentCoord}')
        #     if nextCurr == 2 and start == None:
        #         start = currentCoord
        #         print(F'next curr is 2 and we have no start, start now current coord: {start}')
        #     if curr == 2 and nextCurr == 2:
        #         print(f'curr was 2 and so is next curr!')
        #         currAvailabilityWidth += currentCoord - priorCoord
        #         print(f'new curr availability width: {currAvailabilityWidth}')
        #     elif nextCurr != 2:
        #         currAvailabilityWidth = 0
        #         start = None
        #         print(f'curr is no longer 2, resetting availability width and start')
        #     curr = nextCurr
        #     if currAvailabilityWidth >= duration:
        #         return [start, start + duration]
        
        # return []
