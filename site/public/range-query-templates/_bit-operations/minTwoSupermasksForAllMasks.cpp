// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/bit-operations/minTwoSupermasksForAllMasks.cpp
#include <bits/stdc++.h>
using namespace std;

// res[mask] = (the smallest, the second smallest) of arr's values that are supermasks of mask (v & mask == mask),
// for every mask below 2^B; -1 in a slot with no such value. Two equal values at different indexes count as two:
// [5, 5] -> (5, 5)
// B = number of bits in max(arr), so res has exactly 2^B entries, one per mask 0 .. 2^B - 1: the smallest power of 2
// above max(arr) (max(arr) = 5 -> 8 entries; 1 entry if arr is empty or all 0); values must be >= 0
// minTwoSupermasksForAllMasks(vector<int>{1, 2, 3}) -> {{1, 2}, {1, 3}, {2, 3}, {3, -1}}   // res[1] = {1, 3}
// O(B * 2^B + N)
// res[mask].first is the smallest, res[mask].second the second smallest
template <class T>
vector<pair<T, T>> minTwoSupermasksForAllMasks(const vector<T>& arr) {
    T mx = 0;
    for (const T& v : arr) {
        if (v < 0) throw invalid_argument("minTwoSupermasksForAllMasks: a value is negative");
        mx = max(mx, v);
    }
    int bits = 0;
    while (bits < 62 && (T(1) << bits) <= mx) bits++;
    int n = 1 << bits;
    const T NONE = T(-1);
    // is a better than b? (NONE loses to everything)
    auto better = [&](T a, T b) { return a != NONE && (b == NONE || a < b); };
    vector<pair<T, T>> res(n, {NONE, NONE});
    // one more value for a slot: it becomes the best, the second, or neither
    auto offer = [&](pair<T, T>& slot, T v) {
        if (v == NONE) return;
        if (slot.first == NONE || !better(slot.first, v)) {
            slot.second = slot.first;
            slot.first = v;
        } else if (slot.second == NONE || !better(slot.second, v)) {
            slot.second = v;
        }
    };
    for (const T& v : arr) offer(res[(size_t)v], v);
    for (int half = 1; half < n; half <<= 1) {
        for (int i = 0; i < n; i++) {
            if (!(i & half)) {
                pair<T, T> from = res[i ^ half];
                offer(res[i], from.first);
                offer(res[i], from.second);
            }
        }
    }
    return res;
}
