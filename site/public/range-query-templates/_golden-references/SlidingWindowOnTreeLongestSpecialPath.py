# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/golden-references/SlidingWindowOnTreeLongestSpecialPath.py
# Sliding window on a tree, as a full solution to LeetCode 3425 "Longest Special Path"
# (https://leetcode.com/problems/longest-special-path/): the longest downward path whose node values are all
# different, and the fewest nodes on a path that long.
# The dfs keeps the root-to-node path as the array the window slides over: pathDists holds the distance from the root
# to each node on it, left is the window's start (the highest node the path may begin at), and latest maps a value to
# its last index on the path. Arriving at a node moves left past the last copy of its value, like an array sliding
# window. Leaving a node undoes exactly what arriving did: left and latest[value] go back to the snapshot taken on
# the way in, so a sibling sees the window as its parent left it.
class Solution:
    def longestSpecialPath(self, edges: List[List[int]], nums: List[int]) -> List[int]:
        
        adj = defaultdict(list) # maps node -> [(adjN, w), ...]
        for a, b, w in edges:
            adj[a].append((b, w))
            adj[b].append((a, w))
        
        left = 0
        latest = {} # maps val -> last index on our path

        n = len(nums)
        pathDists = [0] # will live track our distance from the root (across weighted edges) for each node as we dfs down

        resLength = 0
        resMin = inf


        def dfs(node, parent):
            nonlocal left
            nonlocal resLength
            nonlocal resMin

            pathI = len(pathDists) - 1

            # grab a snapshot before we dfs, so we can restore
            oldLeft = left
            oldLatest = latest.get(nums[node])

            if oldLatest is not None:
                left = max(left, oldLatest + 1)

            latest[nums[node]] = pathI

            length = pathDists[pathI] - pathDists[left]
            nodeCount = pathI - left + 1

            if length > resLength:
                resLength = length
                resMin = nodeCount
            elif length == resLength:
                resMin = min(resMin, nodeCount)

            for adjN, w in adj[node]:
                if adjN == parent:
                    continue

                pathDists.append(pathDists[-1] + w)
                dfs(adjN, node)
                pathDists.pop()

            if oldLatest is None:
                del latest[nums[node]]
            else:
                latest[nums[node]] = oldLatest

            left = oldLeft

        dfs(0, -1)
        return [resLength, resMin]
