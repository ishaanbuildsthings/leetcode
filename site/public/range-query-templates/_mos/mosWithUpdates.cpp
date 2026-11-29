// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/mos/mosWithUpdates.cpp
#include <bits/stdc++.h>
using namespace std;
// Paste everything below inside your function.
// Mo's with point updates, O(n^(5/3)). Example fill: range distinct count.
// Assumes your function has: vector<int> nums, vector<vector<int>> problemInputQueries ([1, idx, val] or [2, l, r]); values in [1, n]

// ==================== BOILERPLATE: sanitizer skip ====================
// MO_HOT turns off sanitizer checks for the hot region, only in builds that have sanitizers (LeetCode: ~3-5x faster)
// to debug with sanitizers on, replace this with: #define MO_HOT and #define MO_REGION
#ifndef MO_HOT
#ifndef __has_feature
#define __has_feature(x) 0
#endif
#if defined(__SANITIZE_ADDRESS__) || __has_feature(address_sanitizer)
#define MO_HOT __attribute__((no_sanitize("undefined", "address")))
#define MO_REGION MO_HOT
#else
#define MO_HOT
#define MO_REGION __attribute__((always_inline))
#endif
#endif

// ==================== FILL: types ====================
struct Update {
    int pos;
    long long newVal; // or chmaxVal, delta, ...; applyUpdateToValue says how it applies
};
struct Query {
    int left;
    int right;
    int numUpdatesBeforeThisQuery; // updates.size() when the query arrives
    // extra fields (e.g. int k); only read in answerQuery
};
// value arr[update.pos] holds after the update; boilerplate only uses update.pos and this
auto applyUpdateToValue = [&](long long oldVal, const Update& update) {
    return update.newVal;              // assign
    // return max(oldVal, update.chmaxVal);   // chmax
    // return oldVal + update.delta;          // add
};

// ==================== FILL: read input ====================
// goal: populate updates and rangeQueries
vector<long long> arr(nums.begin(), nums.end()); // the array Mo's runs over; updates write into it, hooks read it
vector<Update> updates;
vector<Query> rangeQueries;
// loop over problemInputQueries (the problem's original input queries)
for (auto& rawQuery : problemInputQueries) {
    if (rawQuery[0] == 1) {
        updates.push_back({rawQuery[1], rawQuery[2]});
    } else {
        rangeQueries.push_back({rawQuery[1], rawQuery[2], (int)updates.size()});
    }
}

// ==================== BOILERPLATE: ordering ====================
using Value = decltype(arr)::value_type;
vector<Value> updateOld(updates.size()), updateNew(updates.size());
vector<int> order(rangeQueries.size());
{
    vector<Value> simulated = arr;
    for (int i = 0; i < (int)updates.size(); i++) {
        int pos = updates[i].pos;
        updateOld[i] = simulated[pos];
        updateNew[i] = applyUpdateToValue(simulated[pos], updates[i]);
        simulated[pos] = updateNew[i];
    }
    int n = arr.size(), queryCount = rangeQueries.size(), updateCount = updates.size();
    if (queryCount > 0) {
        int blockSize;
        if (updateCount == 0) {
            blockSize = max(1, (int)(n / sqrt((double)queryCount)));
        } else {
            blockSize = (int)(2 * cbrt((double)n * n * updateCount / queryCount));
            blockSize = max(blockSize, (int)(n / sqrt((double)queryCount)));
            blockSize = max(1, min(blockSize, n));
        }
        vector<pair<unsigned long long, int>> keyed(queryCount);
        for (int i = 0; i < queryCount; i++) {
            unsigned long long leftBlock = rangeQueries[i].left / blockSize;
            unsigned long long rightBlock = rangeQueries[i].right / blockSize;
            unsigned long long time = rangeQueries[i].numUpdatesBeforeThisQuery;
            if (updateCount == 0) {
                unsigned long long right = (leftBlock & 1) ? (n - rangeQueries[i].right) : rangeQueries[i].right;
                keyed[i] = {(leftBlock << 40) | right, i};
            } else {
                if (leftBlock & 1) rightBlock = (n / blockSize + 1) - rightBlock;
                if (rightBlock & 1) time = updateCount - time;
                keyed[i] = {(leftBlock << 44) | (rightBlock << 24) | time, i};
            }
        }
        sort(keyed.begin(), keyed.end());
        for (int i = 0; i < queryCount; i++) order[i] = keyed[i].second;
    }
}

// ==================== BOILERPLATE: hot region ====================
// state, hooks, output and driver all live in this one lambda so they compile together
// (fast with sanitizers); `answer` comes back out of it
auto& arrVector = arr;
auto answer = [&]() MO_REGION {
    // current window is arr[L..R], read by the hooks; arr is a raw pointer in here
    Value* arr = arrVector.data();
    int L = 0;
    int R = -1;

    // ==================== FILL: state ====================
    vector<int> freq(arrVector.size() + 1, 0); // values are in [1, n]
    int distinct = 0;

    // ==================== FILL: hooks ====================
    // arr[L] just entered (L already moved left)
    auto addL = [&]() MO_HOT {
        freq[arr[L]]++;
        if (freq[arr[L]] == 1) {
            distinct++;
        }
    };
    // arr[R] just entered (R already moved right)
    auto addR = [&]() MO_HOT {
        freq[arr[R]]++;
        if (freq[arr[R]] == 1) {
            distinct++;
        }
    };
    // arr[L] about to leave (L moves right after)
    auto remL = [&]() MO_HOT {
        freq[arr[L]]--;
        if (freq[arr[L]] == 0) {
            distinct--;
        }
    };
    // arr[R] about to leave (R moves left after)
    auto remR = [&]() MO_HOT {
        freq[arr[R]]--;
        if (freq[arr[R]] == 0) {
            distinct--;
        }
    };
    // only called when L <= pos <= R; arr[pos] still holds oldVal
    auto updateInside = [&](int pos, long long oldVal, long long newVal) MO_HOT {
        freq[oldVal]--;
        if (freq[oldVal] == 0) {
            distinct--;
        }
        freq[newVal]++;
        if (freq[newVal] == 1) {
            distinct++;
        }
    };

    // ==================== FILL: output ====================
    // answer[i] is the result for rangeQueries[i]; the driver fills it by calling answerQuery
    vector<int> answer(rangeQueries.size());
    // return the answer for this query; the window is exactly [query.left, query.right]
    // with numUpdatesBeforeThisQuery updates applied, and any extra Query fields are on query
    auto answerQuery = [&](const Query& query) MO_HOT {
        return distinct;
    };

    // ==================== BOILERPLATE: driver ====================
    // moves the window to each query in Mo's order, then writes answer[queryIndex] = answerQuery(query)
    auto setValue = [&](int pos, Value value) MO_HOT {
        if (L <= pos && pos <= R) {
            updateInside(pos, arr[pos], value);
        }
        arr[pos] = value;
    };
    const int* orderData = order.data();
    const Query* queryData = rangeQueries.data();
    const Update* updateData = updates.data();
    const Value* newData = updateNew.data();
    const Value* oldData = updateOld.data();
    auto* answerData = answer.data();
    int T = 0;
    for (int k = 0; k < (int)order.size(); k++) {
        int queryIndex = orderData[k];
        const Query& query = queryData[queryIndex];
        int targetLeft = query.left;
        int targetRight = query.right;
        int targetTime = query.numUpdatesBeforeThisQuery;
        while (L > targetLeft) {
            L--;
            addL();
        }
        while (R < targetRight) {
            R++;
            addR();
        }
        while (L < targetLeft) {
            remL();
            L++;
        }
        while (R > targetRight) {
            remR();
            R--;
        }
        while (T < targetTime) {
            setValue(updateData[T].pos, newData[T]);
            T++;
        }
        while (T > targetTime) {
            T--;
            setValue(updateData[T].pos, oldData[T]);
        }
        answerData[queryIndex] = answerQuery(query);
    }
    return answer;
}();

// ==================== FILL: use answer ====================
// answer[i] is the result for rangeQueries[i], in input order
return answer;
