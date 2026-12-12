class Solution:
    def minimumJumps(self, forbidden: List[int], a: int, b: int, x: int) -> int:
        if x == 0:
            return 0

        fSet = set(forbidden)
        big = max(forbidden)
        q = collections.deque()
        seen = {(0, False)}
        q.append((0, False)) # holds (pos, was last back)
        steps = 0
        while q:
            length = len(q)
            steps += 1
            for _ in range(length):
                pos, wasLastBack = q.popleft()
                left = pos - b
                right = pos + a
                if (left == x and not wasLastBack) or right == x:
                    return steps

                rightTup = (right, False)
                # very tricky upper bound, see this comment:
#                 I think that the easiest way to think of this is to imagine a few situations.

# Easiest is if a > b then once the current value has exceeded the reach of MAX = x + b then you can never get back. Seems you have that part down.

# The tricky situations start to happen when if a < b. In this situation you can start to use combinations of +a and -b where you have the net result to walk backwards through the number line regardless of the limit on how many times in a row you can go backwards. If you ignored forbidden, then the furthest you ever need to go to create the walk back effect is MAX = x + a + b anything beyond that would potentially still be valid work, but it is unnecessary.

# Now if you do factor in the forbidden and you have a forbidden value that is out beyond x, you now have to use +a and -b to dance around a forbidden value that is now trying really hard to get in the way. So now to exceed this new artificial problem its not enough to just look at MAX = x + a + b, you now how to go out beyond the biggest possible forbidden value MAX = max(forbidden) + a + b before you can reasonably assume you exhausted all options and we are wasting time.
                if not rightTup in seen and not right in fSet and right <= max(x + a + b,big+a+b):
                    seen.add(rightTup)
                    q.append(rightTup)

                if not wasLastBack and not left in fSet and left >= 0:
                    leftTup = (left, True)
                    if not leftTup in seen:
                        seen.add(leftTup)
                        q.append(leftTup)
                    
        return -1


        