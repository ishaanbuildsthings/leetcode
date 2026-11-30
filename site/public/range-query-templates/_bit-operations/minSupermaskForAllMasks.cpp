// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/bit-operations/minSupermaskForAllMasks.cpp
#include <bits/stdc++.h>
using namespace std;

// res[mask] = the smallest of arr's values that is a supermask of mask (v & mask == mask), for every mask below 2^B;
// -1 where no value is
// B = number of bits in max(arr), so res has exactly 2^B entries, one per mask 0 .. 2^B - 1: the smallest power of 2
// above max(arr) (max(arr) = 5 -> 8 entries; 1 entry if arr is empty or all 0); values must be >= 0
// minSupermaskForAllMasks(vector<int>{1, 4, 5}) -> {1, 1, -1, -1, 4, 5, -1, -1}   // res[4] = 4
// O(B * 2^B + N)
template <class T>
vector<T> minSupermaskForAllMasks(const vector<T>& arr) {
    T mx = 0;
    for (const T& v : arr) {
        if (v < 0) throw invalid_argument("minSupermaskForAllMasks: a value is negative");
        mx = max(mx, v);
    }
    int bits = 0;
    while (bits < 62 && (T(1) << bits) <= mx) bits++;
    int n = 1 << bits;
    const T NONE = T(-1);
    // is a better than b? (NONE loses to everything)
    auto better = [&](T a, T b) { return a != NONE && (b == NONE || a < b); };
    vector<T> res(n, NONE);
    for (const T& v : arr) res[(size_t)v] = v;
    for (int half = 1; half < n; half <<= 1) {
        for (int i = 0; i < n; i++) {
            if (!(i & half)) {
                if (better(res[i ^ half], res[i])) res[i] = res[i ^ half];
            }
        }
    }
    return res;
}
