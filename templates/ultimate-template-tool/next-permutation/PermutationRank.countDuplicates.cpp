// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/next-permutation/PermutationRank.countDuplicates.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// Where arrOrString sits among all N! rearrangements, sorted lexicographically, 1-indexed, mod anything
// (a vector of any comparable values, or a string). Equal values count as different items: "aab" has 6 rearrangements,
// and the copies equal to arrOrString all share its rank, 1 + how many rearrangements are strictly smaller
//
// permutationRank(string("cba"), 1e9 + 7)          -> 6
// permutationRank(string("aabaa"), 1e9 + 7)        -> 49       (48 of the 120 come before it)
// permutationRank(vector<int>{3, 1, 2}, 1e9 + 7)   -> 5
// permutationRank(arr, LLONG_MAX)                  -> the exact rank, while it's below LLONG_MAX
//
// mod must be >= 1 (doesn't need to be prime)
// O(N log N)
template <typename Seq>
long long permutationRank(const Seq& arrOrString, long long mod) {
    using i128 = __int128;
    int n = arrOrString.size();
    if (mod < 1) throw invalid_argument("permutationRank: mod must be >= 1");

    vector<int> order(n), rk(n);
    iota(order.begin(), order.end(), 0);
    sort(order.begin(), order.end(), [&](int i, int j) { return arrOrString[i] < arrOrString[j]; });
    int d = 0;
    for (int k = 0; k < n; k++) {
        if (k && arrOrString[order[k - 1]] < arrOrString[order[k]]) d++;
        rk[order[k]] = d;
    }
    d++;

    vector<int> cnt(d, 0), fen(d + 1, 0);
    long long restFact = 1 % mod;  // (len - 1)!: the arrangements of everything after position s
    long long smaller = 0;         // how many rearrangements of the suffix from s on come before it
    for (int s = n - 1; s >= 0; s--) {
        int v = rk[s], len = n - s;
        cnt[v]++;
        if (len > 1) restFact = (i128)restFact * (len - 1) % mod;
        for (int i = v + 1; i <= d; i += i & -i) fen[i]++;
        int below = 0;
        for (int i = v; i > 0; i -= i & -i) below += fen[i];
        // smaller: any of the below smaller values first, then anything after it; or any of the cnt[v] copies of this
        // value first, then a smaller arrangement of the rest
        smaller = ((i128)below * restFact + (i128)cnt[v] * smaller) % mod;
    }
    return (smaller + 1) % mod;
}
