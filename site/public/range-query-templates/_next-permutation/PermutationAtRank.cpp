// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/next-permutation/PermutationAtRank.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// The k-th (1-indexed) of the distinct rearrangements of items, sorted lexicographically (items: a vector of any
// comparable values, or a string; the inverse of permutationRank). Equal values are interchangeable: "aab" has 3
// rearrangements, not 6. A k past the number of rearrangements loops around (k = count + 1 is the smallest again)
//
// permutationAtRank(string("abc"), 6)        -> "cba"
// permutationAtRank(string("aabaa"), 3)      -> "aabaa"    (aaaab, aaaba, aabaa)
// permutationAtRank(vector<int>{3, 1, 2}, 5) -> {3, 1, 2}
//
// Needs k >= 1. O(N log N)
template <typename Seq>
Seq permutationAtRank(Seq items, long long k) {
    using i128 = __int128;
    if (k < 1) throw invalid_argument("permutationAtRank: needs k >= 1");
    int n = items.size();
    sort(items.begin(), items.end());  // rank 1
    vector<int> rk(n);
    vector<typename Seq::value_type> vals;
    for (int i = 0; i < n; i++) {
        if (vals.empty() || vals.back() < items[i]) vals.push_back(items[i]);
        rk[i] = vals.size() - 1;
    }
    int d = vals.size();

    long long steps = k - 1;  // how far past the smallest
    vector<int> cnt, fen;
    i128 arrangements, after, afterNext;
    int s;
    while (true) {  // at most twice: once more if k loops around
        if (steps == 0) return items;
        i128 cap = ((i128)steps + 1) * (n + 1);
        cnt.assign(d, 0), fen.assign(d + 1, 0);
        arrangements = 1, after = 0, afterNext = 0;
        s = n;
        while (after < steps && s > 0) {
            s--;
            int v = rk[s], len = n - s;
            cnt[v]++;
            int atMost = 0;
            for (int i = v + 1; i <= d; i += i & -i) fen[i]++;
            for (int i = v + 1; i > 0; i -= i & -i) atMost += fen[i];
            arrangements = min(cap, arrangements * len / cnt[v]);
            afterNext = after;
            after = min(cap, after + arrangements * (len - atMost) / len);
        }
        if (after >= steps) break;
        steps = (long long)(steps % arrangements);  // fewer than k rearrangements in all (exact here): loop around
    }

    int v = rk[s], len = n - s, w = v + 1;
    i128 r = steps - afterNext - 1;
    for (;; w++) {
        if (!cnt[w]) continue;
        i128 c = arrangements * cnt[w] / len;
        if (r < c) break;
        r -= c;
    }

    vector<int> rest(rk.begin() + s, rk.end());
    sort(rest.begin(), rest.end());
    rest.erase(find(rest.begin(), rest.end(), w));
    int m = rest.size(), t = m;
    vector<int> tc(d, 0);
    i128 tailCount = 1;
    while (tailCount <= r) {
        t--;
        tc[rest[t]]++;
        tailCount = tailCount * (m - t) / tc[rest[t]];
    }
    int lo = t < m ? rest[t] : 0;
    for (int pos = t; pos < m; pos++) {
        for (int x = lo;; x++) {
            if (!tc[x]) continue;
            i128 c = tailCount * tc[x] / (m - pos);
            if (r < c) {
                rest[pos] = x, tc[x]--, tailCount = c;
                break;
            }
            r -= c;
        }
    }

    items[s] = vals[w];
    for (int j = 0; j < m; j++) items[s + 1 + j] = vals[rest[j]];
    return items;
}
