// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/next-permutation/PrevPermutationSteps.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// Can pass in a vector of any comparable values (ints, longs, negatives, chars) or a string, and a # of steps which can
// be very large
// Returns a new permutation in the same format, that many steps backward, with looping behavior around to the
// lexicographical largest permutation if we step past the lexicographical min
template <typename Seq>
Seq prevPermutation(Seq arrOrString, long long steps) {
    using i128 = __int128;
    if (steps < 0) throw invalid_argument("prevPermutation: needs steps >= 0");
    int n = arrOrString.size();
    if (steps == 0) return arrOrString;

    // rank the values largest first: stepping back is stepping forward in the reversed order
    vector<int> order(n), rk(n);
    iota(order.begin(), order.end(), 0);
    stable_sort(order.begin(), order.end(), [&](int i, int j) { return arrOrString[j] < arrOrString[i]; });
    vector<typename Seq::value_type> vals;
    for (int k = 0; k < n; k++) {
        int i = order[k];
        if (vals.empty() || arrOrString[i] < vals.back()) vals.push_back(arrOrString[i]);
        rk[i] = vals.size() - 1;
    }
    int d = vals.size();

    i128 cap = ((i128)steps + 1) * (n + 1);
    vector<int> cnt(d, 0), fen(d + 1, 0);
    i128 arrangements = 1, before = 0, beforeNext = 0;
    int s = n;
    while (before < steps) {
        if (s == 0) {
            // fewer than steps arrangements come before arrOrString: loop around to the largest and count on from there
            // arrangements: how many in all (or more than steps)
            long long r = (long long)((steps - before - 1) % arrangements);
            sort(arrOrString.begin(), arrOrString.end(), [](const auto& a, const auto& b) { return b < a; });
            return prevPermutation(arrOrString, r);
        }
        s--;
        int v = rk[s], len = n - s;
        cnt[v]++;
        int atMost = 0;
        for (int i = v + 1; i <= d; i += i & -i) fen[i]++;
        for (int i = v + 1; i > 0; i -= i & -i) atMost += fen[i];
        arrangements = min(cap, arrangements * len / cnt[v]);
        beforeNext = before;
        before = min(cap, before + arrangements * (len - atMost) / len);
    }

    int v = rk[s], len = n - s, w = v + 1;
    i128 r = steps - beforeNext - 1;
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

    arrOrString[s] = vals[w];
    for (int k = 0; k < m; k++) arrOrString[s + 1 + k] = vals[rest[k]];
    return arrOrString;
}
