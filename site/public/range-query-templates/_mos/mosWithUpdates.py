# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/mos/mosWithUpdates.py
# Paste everything below inside your function.
# Mo's with point updates, O(n^(5/3)). Example fill: range distinct count.
# Assumes your function has: nums, problemInputQueries ([1, idx, val] or [2, l, r]); values in [1, n]

# ==================== FILL: types ====================
# an update is (pos, newVal); newVal can be chmaxVal, delta, ...; applyUpdateToValue says how it applies
# a query is (left, right, numUpdatesBeforeThisQuery, *extra fields); extra fields are only read in answerQuery
# numUpdatesBeforeThisQuery = len(updates) when the query arrives

# value arr[pos] holds after the update; boilerplate only uses update[0] (pos) and this
def applyUpdateToValue(oldVal, update):
    return update[1]                 # assign
    # return max(oldVal, update[1])  # chmax
    # return oldVal + update[1]      # add

# ==================== FILL: read input ====================
# goal: populate updates and rangeQueries
arr = list(nums)  # the array Mo's runs over; updates write into it, hooks read it
updates = []
rangeQueries = []
# loop over problemInputQueries (the problem's original input queries)
for rawQuery in problemInputQueries:
    if rawQuery[0] == 1:
        updates.append((rawQuery[1], rawQuery[2]))
    else:
        rangeQueries.append((rawQuery[1], rawQuery[2], len(updates)))

# ==================== FILL: state ====================
freq = [0] * (len(arr) + 1)  # values are in [1, n]
distinct = 0

# ==================== BOILERPLATE: window ====================
# current window is arr[L..R], read by the hooks
L = 0
R = -1

# ==================== FILL: hooks ====================
# arr[L] just entered (L already moved left)
def addL():
    nonlocal distinct
    freq[arr[L]] += 1
    if freq[arr[L]] == 1:
        distinct += 1

# arr[R] just entered (R already moved right)
def addR():
    nonlocal distinct
    freq[arr[R]] += 1
    if freq[arr[R]] == 1:
        distinct += 1

# arr[L] about to leave (L moves right after)
def remL():
    nonlocal distinct
    freq[arr[L]] -= 1
    if freq[arr[L]] == 0:
        distinct -= 1

# arr[R] about to leave (R moves left after)
def remR():
    nonlocal distinct
    freq[arr[R]] -= 1
    if freq[arr[R]] == 0:
        distinct -= 1

# only called when L <= pos <= R; arr[pos] still holds oldVal
def updateInside(pos, oldVal, newVal):
    nonlocal distinct
    freq[oldVal] -= 1
    if freq[oldVal] == 0:
        distinct -= 1
    freq[newVal] += 1
    if freq[newVal] == 1:
        distinct += 1

# ==================== FILL: output ====================
# answer[i] is the result for rangeQueries[i]; the driver fills it by calling answerQuery
answer = [0] * len(rangeQueries)

# return the answer for this query; the window is exactly [query[0], query[1]]
# with query[2] updates applied, and any extra fields are on query
def answerQuery(query):
    return distinct

# ==================== BOILERPLATE: ordering ====================
updateOld = [0] * len(updates)
updateNew = [0] * len(updates)
simulated = arr[:]
for i, update in enumerate(updates):
    pos = update[0]
    updateOld[i] = simulated[pos]
    updateNew[i] = applyUpdateToValue(simulated[pos], update)
    simulated[pos] = updateNew[i]

n = len(arr)
queryCount = len(rangeQueries)
updateCount = len(updates)
order = []
if queryCount > 0:
    if updateCount == 0:
        blockSize = max(1, int(n / queryCount ** 0.5))
    else:
        blockSize = int(2 * (n * n * updateCount / queryCount) ** (1 / 3))
        blockSize = max(blockSize, int(n / queryCount ** 0.5))
        blockSize = max(1, min(blockSize, n))

    def sortKey(i):
        left, right, time = rangeQueries[i][0], rangeQueries[i][1], rangeQueries[i][2]
        leftBlock = left // blockSize
        if updateCount == 0:
            return (leftBlock, -right if leftBlock & 1 else right)
        rightBlock = right // blockSize
        return (leftBlock,
                -rightBlock if leftBlock & 1 else rightBlock,
                -time if rightBlock & 1 else time)

    order = sorted(range(queryCount), key=sortKey)

# ==================== BOILERPLATE: driver ====================
# moves the window to each query in Mo's order, then writes answer[queryIndex] = answerQuery(query)
T = 0

def setValue(pos, value):
    if L <= pos <= R:
        updateInside(pos, arr[pos], value)
    arr[pos] = value

for queryIndex in order:
    query = rangeQueries[queryIndex]
    targetLeft, targetRight, targetTime = query[0], query[1], query[2]
    while L > targetLeft:
        L -= 1
        addL()
    while R < targetRight:
        R += 1
        addR()
    while L < targetLeft:
        remL()
        L += 1
    while R > targetRight:
        remR()
        R -= 1
    while T < targetTime:
        setValue(updates[T][0], updateNew[T])
        T += 1
    while T > targetTime:
        T -= 1
        setValue(updates[T][0], updateOld[T])
    answer[queryIndex] = answerQuery(query)

# ==================== FILL: use answer ====================
# answer[i] is the result for rangeQueries[i], in input order
return answer
