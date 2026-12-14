// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/next-permutation/PermutationRank.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// Where arrOrString sits among all of its distinct rearrangements, sorted lexicographically, 1-indexed, mod a prime
// (a vector of any comparable values, or a string). Equal values are interchangeable: "aab" has 3 rearrangements, not 6
//
// permutationRank(string("cba"), 1e9 + 7)          -> 6
// permutationRank(string("aabaa"), 1e9 + 7)        -> 3        (aaaab, aaaba, aabaa)
// permutationRank(vector<int>{3, 1, 2}, 1e9 + 7)   -> 5
// permutationRank(arr, (1LL << 61) - 1)            -> the exact rank, while it's below 2^61 - 1 (a prime)
//
// mod must be a prime > arrOrString.size()
// O(N log N)
template <typename Seq>
long long permutationRank(const Seq& arrOrString, long long mod) {
    using i128 = __int128;
    int n = arrOrString.size();
    if (mod <= n) throw invalid_argument("permutationRank: mod must be a prime > arrOrString.size()");

    vector<int> order(n), rk(n);
    iota(order.begin(), order.end(), 0);
    sort(order.begin(), order.end(), [&](int i, int j) { return arrOrString[i] < arrOrString[j]; });
    int d = 0;
    for (int k = 0; k < n; k++) {
        if (k && arrOrString[order[k - 1]] < arrOrString[order[k]]) d++;
        rk[order[k]] = d;
    }
    d++;

    vector<long long> inv(n + 1, 1);
    for (int i = 2; i <= n; i++) inv[i] = (mod - (i128)(mod / i) * inv[mod % i] % mod) % mod;

    vector<int> cnt(d, 0), fen(d + 1, 0);
    long long arrangements = 1;  // distinct rearrangements of the suffix from s on
    long long smaller = 0;       // how many rearrangements of the suffix from s on come before it
    for (int s = n - 1; s >= 0; s--) {
        int v = rk[s], len = n - s;
        cnt[v]++;
        for (int i = v + 1; i <= d; i += i & -i) fen[i]++;
        int below = 0;
        for (int i = v; i > 0; i -= i & -i) below += fen[i];
        // the suffix's rearrangements, split evenly by first value: below / len of them start smaller
        arrangements = (i128)arrangements * len % mod * inv[cnt[v]] % mod;
        smaller = (smaller + (i128)arrangements * below % mod * inv[len]) % mod;
    }
    return (smaller + 1) % mod;
}
