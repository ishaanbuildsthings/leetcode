class Solution:
    def minAvailableDuration(self, slots1: List[List[int]], slots2: List[List[int]], duration: int) -> List[int]:
        OPEN1 = 1
        OPEN2 = 2
        CLOSE1 = 3
        CLOSE2 = 4

        events = [] # holds (time, etype)

        for l, r in slots1:
            events.append((l, OPEN1))
            events.append((r, CLOSE1))

        for l, r in slots2:
            events.append((l, OPEN2))
            events.append((r, CLOSE2))
        
        open1State = None # none if not open, otherwise the time they started
        open2State = None
        
        for etimeKey, etype in sorted(events):
            if etype == OPEN1:
                open1State = etimeKey
            elif etype == OPEN2:
                open2State = etimeKey
            if etype == CLOSE1:
                if open1State is not None and open2State is not None:
                    width = min(etimeKey - open1State, etimeKey - open2State)
                    if width >= duration:
                        return max(open1State, open2State), max(open1State, open2State) + duration
                open1State = None
            elif etype == CLOSE2:
                if open2State is not None and open1State is not None:
                    width = min(etimeKey - open2State, etimeKey - open1State)
                    if width >= duration:
                        return max(open2State, open1State), max(open2State, open1State) + duration
                open2State = None
            
        return []

