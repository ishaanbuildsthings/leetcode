// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/isSorted-pointGet/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: isSorted pointGet
// @data-structure-type: prefix-sum
// @letters: same
// @complexities:
//   isSorted: 1
//   pointGet: 1
//   build: N
// @memory:
//   layout: none
//   node: numDrops[1*N]
//   tags: none
//   other: arr[1*N]

// "Is a[l..r] sorted?" (non-decreasing: equal neighbors are fine) on an array that never changes.
// A drop is an index i with a[i] > a[i + 1]. a[l..r] is sorted exactly when there is no drop at l..r-1, so prefix
// counts of drops answer it. For non-increasing, build it on the reversed or negated array. T: any type with <.
template <typename T>
struct RangeIsSorted {
    int n;
    vector<T> arr;
    vector<int> numDrops;  // numDrops[i]: how many drops are at indices < i

    // O(N)
    explicit RangeIsSorted(const vector<T>& a) : n((int)a.size()), arr(a), numDrops(a.size()) {
        for (int i = 1; i < n; i++) numDrops[i] = numDrops[i - 1] + (arr[i] < arr[i - 1]);
    }

    // O(1) -- is a[l..r] non-decreasing; needs 0 <= l <= r < n, else throws out_of_range
    bool isSorted(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("isSorted: needs 0 <= l <= r < n");
        return numDrops[l] == numDrops[r];
    }

    // O(1) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(int i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return arr[i];
    }
};
