# """
# This is the ArrayReader's API interface.
# You should not implement it, or speculate about its implementation
# """
#class ArrayReader(object):
#	 # Compares 4 different elements in the array
#	 # return 4 if the values of the 4 elements are the same (0 or 1).
#	 # return 2 if three elements have a value equal to 0 and one element has value equal to 1 or vice versa.
#	 # return 0 : if two element have a value equal to 0 and two elements have a value equal to 1.
#    def query(self, a: int, b: int, c: int, d: int) -> int:
#
#	 # Returns the length of the array
#    def length(self) -> int:
#

class Solution:
    def guessMajority(self, reader: 'ArrayReader') -> int:
        sz = reader.length()
        init = reader.query(0, 1, 2, 3)
        sameAsIndex3 = 1
        differentFromIndex3 = 0
        differentIndex = -1
        index4SameAsIndex3 = False
        for nxt in range(4, sz):
            qry = reader.query(0, 1, 2, nxt)
            if qry == init:
                sameAsIndex3 += 1
                if nxt == 4:
                    index4SameAsIndex3 = True
            else:
                differentFromIndex3 += 1
                differentIndex = nxt
        
        # find how 0 1 and 2 compare to 3, by swapping each one out for 4
        swapQueries = [
            reader.query(1, 2, 3, 4),
            reader.query(0, 2, 3, 4),
            reader.query(0, 1, 3, 4),
        ]
        for i in range(3):
            sameAsIndex4 = swapQueries[i] == init
            if sameAsIndex4 == index4SameAsIndex3:
                sameAsIndex3 += 1
            else:
                differentFromIndex3 += 1
                differentIndex = i
        
        if sameAsIndex3 > differentFromIndex3:
            return 3
        if differentFromIndex3 > sameAsIndex3:
            return differentIndex
        return -1