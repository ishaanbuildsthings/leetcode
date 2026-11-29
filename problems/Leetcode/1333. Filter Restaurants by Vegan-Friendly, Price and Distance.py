class Solution:
    def filterRestaurants(self, restaurants: List[List[int]], veganFriendly: int, maxPrice: int, maxDistance: int) -> List[int]:
        filtered = []
        for i in range(len(restaurants)):
            r = restaurants[i]
            if veganFriendly and r[2] == 0:
                continue
            if r[3] > maxPrice:
                continue
            if r[4] > maxDistance:
                continue
            filtered.append(r)
        filtered.sort(key=lambda t: (-t[1], -t[0]))
        return [tup[0] for tup in filtered]