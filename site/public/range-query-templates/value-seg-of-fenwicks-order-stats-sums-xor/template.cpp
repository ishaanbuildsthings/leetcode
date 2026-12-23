// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/value-seg-of-fenwicks-order-stats-sums-xor/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: countGtX countGteX countInValRange countLtX countLteX countOccurrences getAll kthSmallest largestLtX largestLteX maxAll minAll pointAssign pointGet rangeMax rangeMin rangeSum smallestGtX smallestGteX sumAbsDiffToX sumAll sumGtX sumGteX sumInValRange sumKthLargestRange sumKthSmallestRange sumLargestK sumLtX sumLteX sumSmallestK xorGtX xorGteX xorInValRange xorLtX xorLteX
// @data-structure-type: value-seg-of-fenwicks
// @values: offline
// @complexities:
//   countGtX: log^2(N)
//   countGteX: log^2(N)
//   countInValRange: log^2(N)
//   countLtX: log^2(N)
//   countLteX: log^2(N)
//   countOccurrences: log(N)
//   getAll: N
//   kthSmallest: log^2(N)
//   largestLtX: log^2(N)
//   largestLteX: log^2(N)
//   maxAll: log^2(N)
//   minAll: log^2(N)
//   pointAssign: log^2(N)
//   pointGet: 1
//   rangeMax: log^2(N)
//   rangeMin: log^2(N)
//   rangeSum: log(N)
//   smallestGtX: log^2(N)
//   smallestGteX: log^2(N)
//   sumAbsDiffToX: log^2(N)
//   sumAll: 1
//   sumGtX: log^2(N)
//   sumGteX: log^2(N)
//   sumInValRange: log^2(N)
//   sumKthLargestRange: log^2(N)
//   sumKthSmallestRange: log^2(N)
//   sumLargestK: log^2(N)
//   sumLtX: log^2(N)
//   sumLteX: log^2(N)
//   sumSmallestK: log^2(N)
//   xorGtX: log^2(N)
//   xorGteX: log^2(N)
//   xorInValRange: log^2(N)
//   xorLtX: log^2(N)
//   xorLteX: log^2(N)
//   build: N*log(N)
// @memory:
//   layout: pow2-iterative
//   node: pos[1*N*log(N)] cnt[1*N*log(N)] sm[1*N*log(N)] xr[1*N*log(N)]
//   tags: none
//   other: vals[1*N] A[1*N] start[2*N]
//   note: the constructor takes every (i, v) a pointAssign will ever use, so N is the array length plus that list's length; a seg tree over those values, each node keeping the positions that ever hold one of its values with Fenwick trees over them; every (position, value) pair is in log N nodes

// a[l..r] as a sorted multiset, with point assigns, offline. A seg tree over the values (every value the array ever
// holds, sorted: the initial ones and the ones listed for pointAssign); value node x keeps the sorted positions that
// ever hold one of its values, with a Fenwick tree over them counting the positions that hold one now. The k-th
// smallest of a[l..r] walks down from the root: the left child's positions in [l, r] (two binary searches and two
// Fenwick prefixes) say whether to go left, so a query is O(log N) levels of O(log N) work. A point assign changes one
// Fenwick entry in each node above the old value and above the new one. All indices 0-based, ranges inclusive.
// Offline: the constructor takes every (i, v) that a pointAssign will ever use (read every query first). For adds or
// chmax / chmin, work out the new value yourself and list that.
// T: int, long long, ...; sums are kept in S (long long for small T).
template <typename T>
struct OfflineOrderStats {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    int n, size = 1;  // value node x: x = 1 is the root, children 2x and 2x + 1, leaf size + k holds vals[k]
    vector<T> vals;  // every value a[i] ever holds, sorted, distinct
    vector<int> A;  // a[i] = vals[A[i]]
    vector<int> start, pos;  // node x's positions (sorted, distinct) are pos[start[x] .. start[x + 1] - 1]
    vector<int> cnt;  // per node, a Fenwick tree (1-indexed from start[x]) of how many hold a value now ...
    vector<S> sm;  // ... the sum of those values
    vector<T> xr;  // ... the xor of those values
    S tot = 0;  // a[0] + ... + a[n - 1]

    // O(N log N) -- arr: the initial array. updates: every (i, v) that pointAssign will ever be called with (any order,
    // repeats are fine); N in the costs is arr.size() + updates.size()
    OfflineOrderStats(const vector<T>& arr, const vector<pair<int, T>>& updates) : n((int)arr.size()), vals(arr), A(n) {
        for (auto& [i, v] : updates) vals.push_back(v);
        sort(vals.begin(), vals.end());
        vals.erase(unique(vals.begin(), vals.end()), vals.end());
        while (size < (int)vals.size()) size *= 2;
        auto idx = [&](T v) { return int(lower_bound(vals.begin(), vals.end(), v) - vals.begin()); };
        vector<pair<int, int>> occ;  // (position, value index) for every value a position ever holds
        for (int i = 0; i < n; i++) A[i] = idx(arr[i]), occ.push_back({i, A[i]});
        for (auto& [i, v] : updates)
            if (0 <= i && i < n) occ.push_back({i, idx(v)});
        sort(occ.begin(), occ.end());
        occ.erase(unique(occ.begin(), occ.end()), occ.end());
        start.assign(2 * size + 1, 0);
        vector<int> last(2 * size, -1);  // the last position added to each node (positions come in order)
        for (auto [i, k] : occ)
            for (int x = k + size; x; x >>= 1)
                if (last[x] != i) last[x] = i, start[x + 1]++;
        for (int x = 0; x < 2 * size; x++) start[x + 1] += start[x];
        pos.resize(start[2 * size]);
        vector<int> fill(start.begin(), start.end() - 1);
        last.assign(2 * size, -1);
        for (auto [i, k] : occ)
            for (int x = k + size; x; x >>= 1)
                if (last[x] != i) last[x] = i, pos[fill[x]++] = i;
        cnt.assign(pos.size(), 0);
        sm.assign(pos.size(), 0);
        xr.assign(pos.size(), 0);
        for (int i = 0; i < n; i++) {
            tot += arr[i];
            for (int x = A[i] + size; x; x >>= 1) {
                int j = int(lower_bound(pos.begin() + start[x], pos.begin() + start[x + 1], i) - pos.begin());
                cnt[j]++;
                sm[j] += arr[i];
                xr[j] ^= arr[i];
            }
        }
        for (int x = 1; x < 2 * size; x++)  // each node's raw entries -> a Fenwick tree, in O(its size)
            for (int j = start[x], e = start[x + 1]; j < e; j++) {
                int t = j - start[x] + 1, p = j + (t & -t);
                if (p < e) {
                    cnt[p] += cnt[j];
                    sm[p] += sm[j];
                    xr[p] ^= xr[j];
                }
            }
    }

    // O(1) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(long long i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return vals[A[i]];
    }

    // O(N) -- the whole array
    vector<T> getAll() const {
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = vals[A[i]];
        return out;
    }

    // O(log^2(N)) -- a[i] = v; (i, v) must be one of the constructor's updates (or v == a[i]), else throws
    // invalid_argument; needs 0 <= i < n, else throws out_of_range
    void pointAssign(long long i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointAssign: needs 0 <= i < n");
        int old = A[i], k = int(lower_bound(vals.begin(), vals.end(), v) - vals.begin());
        if (k == old) return;
        if (k == (int)vals.size() || vals[k] != v || !holds(k + size, (int)i))
            throw invalid_argument("pointAssign: (i, v) was not listed in the constructor's updates");
        tot += S(v) - vals[old];
        move((int)i, old, -1), move((int)i, k, 1), A[i] = k;
    }

    // O(log^2(N)) -- # of values < x in a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    long long countLtX(long long l, long long r, T x) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("countLtX: needs 0 <= l <= r < n");
        return below(l, r, lowerIdx(x), cnt);
    }

    // O(log^2(N)) -- # of values <= x in a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    long long countLteX(long long l, long long r, T x) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("countLteX: needs 0 <= l <= r < n");
        return below(l, r, upperIdx(x), cnt);
    }

    // O(log^2(N)) -- # of values > x in a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    long long countGtX(long long l, long long r, T x) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("countGtX: needs 0 <= l <= r < n");
        return r - l + 1 - countLteX(l, r, x);
    }

    // O(log^2(N)) -- # of values >= x in a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    long long countGteX(long long l, long long r, T x) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("countGteX: needs 0 <= l <= r < n");
        return r - l + 1 - countLtX(l, r, x);
    }

    // O(log^2(N)) -- # of i in [l, r] with lowVal <= a[i] <= highVal (0 if lowVal > highVal); needs 0 <= l <= r < n,
    // else throws out_of_range
    long long countInValRange(long long l, long long r, T lowVal, T highVal) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("countInValRange: needs 0 <= l <= r < n");
        if (lowVal > highVal) return 0;
        return below(l, r, upperIdx(highVal), cnt) - below(l, r, lowerIdx(lowVal), cnt);
    }

    // O(logN) -- # of i in [l, r] with a[i] == x; needs 0 <= l <= r < n, else throws out_of_range
    long long countOccurrences(long long l, long long r, T x) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("countOccurrences: needs 0 <= l <= r < n");
        int k = lowerIdx(x);
        if (k == (int)vals.size() || vals[k] != x) return 0;
        return in(cnt, k + size, l, r);
    }

    // O(log^2(N)) -- the k-th smallest of a[l..r] (k = 1 is the min); needs 0 <= l <= r < n and 1 <= k <= r - l + 1,
    // else throws out_of_range
    T kthSmallest(long long l, long long r, long long k) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("kthSmallest: needs 0 <= l <= r < n");
        if (k < 1 || k > r - l + 1) throw out_of_range("kthSmallest: needs 1 <= k <= r - l + 1");
        return vals[kth(l, r, k)];
    }

    // O(log^2(N)) -- min of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    T rangeMin(long long l, long long r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMin: needs 0 <= l <= r < n");
        return kthSmallest(l, r, 1);
    }

    // O(log^2(N)) -- max of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    T rangeMax(long long l, long long r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMax: needs 0 <= l <= r < n");
        return kthSmallest(l, r, r - l + 1);
    }

    // O(log^2(N)) -- min of the whole array; needs n >= 1, else throws out_of_range
    T minAll() const { return kthSmallest(0, n - 1, 1); }

    // O(log^2(N)) -- max of the whole array; needs n >= 1, else throws out_of_range
    T maxAll() const { return kthSmallest(0, n - 1, n); }

    // O(log^2(N)) -- smallest value >= x in a[l..r], or nullopt; needs 0 <= l <= r < n, else throws out_of_range
    optional<T> smallestGteX(long long l, long long r, T x) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("smallestGteX: needs 0 <= l <= r < n");
        long long c = countLtX(l, r, x);
        if (c == r - l + 1) return nullopt;
        return vals[kth(l, r, c + 1)];
    }

    // O(log^2(N)) -- smallest value > x in a[l..r], or nullopt; needs 0 <= l <= r < n, else throws out_of_range
    optional<T> smallestGtX(long long l, long long r, T x) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("smallestGtX: needs 0 <= l <= r < n");
        long long c = countLteX(l, r, x);
        if (c == r - l + 1) return nullopt;
        return vals[kth(l, r, c + 1)];
    }

    // O(log^2(N)) -- largest value <= x in a[l..r], or nullopt; needs 0 <= l <= r < n, else throws out_of_range
    optional<T> largestLteX(long long l, long long r, T x) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("largestLteX: needs 0 <= l <= r < n");
        long long c = countLteX(l, r, x);
        if (c == 0) return nullopt;
        return vals[kth(l, r, c)];
    }

    // O(log^2(N)) -- largest value < x in a[l..r], or nullopt; needs 0 <= l <= r < n, else throws out_of_range
    optional<T> largestLtX(long long l, long long r, T x) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("largestLtX: needs 0 <= l <= r < n");
        long long c = countLtX(l, r, x);
        if (c == 0) return nullopt;
        return vals[kth(l, r, c)];
    }

    // O(logN) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeSum(long long l, long long r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeSum: needs 0 <= l <= r < n");
        return in(sm, 1, l, r);  // (the root holds every position)
    }

    // O(1) -- a[0] + ... + a[n - 1]
    S sumAll() const { return tot; }

    // O(log^2(N)) -- sum of the values < x in a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S sumLtX(long long l, long long r, T x) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("sumLtX: needs 0 <= l <= r < n");
        return below(l, r, lowerIdx(x), sm);
    }

    // O(log^2(N)) -- sum of the values <= x in a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S sumLteX(long long l, long long r, T x) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("sumLteX: needs 0 <= l <= r < n");
        return below(l, r, upperIdx(x), sm);
    }

    // O(log^2(N)) -- sum of the values > x in a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S sumGtX(long long l, long long r, T x) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("sumGtX: needs 0 <= l <= r < n");
        return rangeSum(l, r) - sumLteX(l, r, x);
    }

    // O(log^2(N)) -- sum of the values >= x in a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S sumGteX(long long l, long long r, T x) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("sumGteX: needs 0 <= l <= r < n");
        return rangeSum(l, r) - sumLtX(l, r, x);
    }

    // O(log^2(N)) -- sum of the a[i] in [l, r] with lowVal <= a[i] <= highVal (0 if lowVal > highVal); needs
    // 0 <= l <= r < n, else throws out_of_range
    S sumInValRange(long long l, long long r, T lowVal, T highVal) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("sumInValRange: needs 0 <= l <= r < n");
        if (lowVal > highVal) return 0;
        return below(l, r, upperIdx(highVal), sm) - below(l, r, lowerIdx(lowVal), sm);
    }

    // O(log^2(N)) -- sum of |a[i] - x| over i in [l, r]; needs 0 <= l <= r < n, else throws out_of_range
    S sumAbsDiffToX(long long l, long long r, T x) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("sumAbsDiffToX: needs 0 <= l <= r < n");
        long long c = countLtX(l, r, x);
        S s = sumLtX(l, r, x);
        return S(x) * c - s + (rangeSum(l, r) - s) - S(x) * (r - l + 1 - c);
    }

    // O(log^2(N)) -- sum of the k smallest values in a[l..r]; needs 0 <= l <= r < n and 0 <= k <= r - l + 1, else
    // throws out_of_range
    S sumSmallestK(long long l, long long r, long long k) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("sumSmallestK: needs 0 <= l <= r < n");
        if (k < 0 || k > r - l + 1) throw out_of_range("sumSmallestK: needs 0 <= k <= r - l + 1");
        return first(l, r, k);
    }

    // O(log^2(N)) -- sum of the k largest values in a[l..r]; needs 0 <= l <= r < n and 0 <= k <= r - l + 1, else
    // throws out_of_range
    S sumLargestK(long long l, long long r, long long k) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("sumLargestK: needs 0 <= l <= r < n");
        if (k < 0 || k > r - l + 1) throw out_of_range("sumLargestK: needs 0 <= k <= r - l + 1");
        return in(sm, 1, l, r) - first(l, r, r - l + 1 - k);
    }

    // O(log^2(N)) -- sum of the kFrom-th..kTo-th smallest values of a[l..r] (1-indexed, inclusive); needs
    // 0 <= l <= r < n and 1 <= kFrom <= kTo <= r - l + 1, else throws out_of_range
    S sumKthSmallestRange(long long l, long long r, long long kFrom, long long kTo) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("sumKthSmallestRange: needs 0 <= l <= r < n");
        if (kFrom < 1 || kFrom > kTo || kTo > r - l + 1)
            throw out_of_range("sumKthSmallestRange: needs 1 <= kFrom <= kTo <= r - l + 1");
        return first(l, r, kTo) - first(l, r, kFrom - 1);
    }

    // O(log^2(N)) -- sum of the kFrom-th..kTo-th largest values of a[l..r] (1-indexed, inclusive; (1, 3) = the 3
    // largest); needs 0 <= l <= r < n and 1 <= kFrom <= kTo <= r - l + 1, else throws out_of_range
    S sumKthLargestRange(long long l, long long r, long long kFrom, long long kTo) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("sumKthLargestRange: needs 0 <= l <= r < n");
        long long m = r - l + 1;
        if (kFrom < 1 || kFrom > kTo
            || kTo > m) throw out_of_range("sumKthLargestRange: needs 1 <= kFrom <= kTo <= r - l + 1");
        return first(l, r, m - kFrom + 1) - first(l, r, m - kTo);
    }

    // O(log^2(N)) -- xor of the values < x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n,
    // else throws out_of_range
    T xorLtX(long long l, long long r, T x) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("xorLtX: needs 0 <= l <= r < n");
        return belowX(l, r, lowerIdx(x));
    }

    // O(log^2(N)) -- xor of the values <= x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n,
    // else throws out_of_range
    T xorLteX(long long l, long long r, T x) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("xorLteX: needs 0 <= l <= r < n");
        return belowX(l, r, upperIdx(x));
    }

    // O(log^2(N)) -- xor of the values > x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n,
    // else throws out_of_range
    T xorGtX(long long l, long long r, T x) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("xorGtX: needs 0 <= l <= r < n");
        return T(xorLteX(l, r, x) ^ inX(1, l, r));
    }

    // O(log^2(N)) -- xor of the values >= x in a[l..r] (copies count); 0 if there are none; needs 0 <= l <= r < n,
    // else throws out_of_range
    T xorGteX(long long l, long long r, T x) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("xorGteX: needs 0 <= l <= r < n");
        return T(xorLtX(l, r, x) ^ inX(1, l, r));
    }

    // O(log^2(N)) -- xor of the a[i] in [l, r] with lowVal <= a[i] <= highVal (copies count); 0 if there are none or
    // lowVal > highVal; needs 0 <= l <= r < n, else throws out_of_range
    T xorInValRange(long long l, long long r, T lowVal, T highVal) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("xorInValRange: needs 0 <= l <= r < n");
        if (lowVal > highVal) return T(0);
        return T(belowX(l, r, upperIdx(highVal)) ^ belowX(l, r, lowerIdx(lowVal)));
    }

    int lowerIdx(T x) const { return int(lower_bound(vals.begin(), vals.end(), x) - vals.begin()); }  // # of values < x
    // # of values <= x
    int upperIdx(T x) const { return int(upper_bound(vals.begin(), vals.end(), x) - vals.begin()); }

    // is position i one of node x's?
    bool holds(int x, int i) const {
        auto e = pos.begin() + start[x + 1], it = lower_bound(pos.begin() + start[x], e, i);
        return it != e && *it == i;
    }

    // position i stops (d = -1) or starts (d = 1) holding vals[k]
    void move(int i, int k, int d) {
        for (int x = k + size; x; x >>= 1) {
            int s = start[x], e = start[x + 1];
            int t = int(lower_bound(pos.begin() + s, pos.begin() + e, i) - pos.begin()) - s + 1;
            for (; s + t - 1 < e; t += t & -t) {
                cnt[s + t - 1] += d;
                sm[s + t - 1] += S(d) * vals[k];
                xr[s + t - 1] ^= vals[k];
            }
        }
    }

    // how many of node x's positions are < l and <= r
    pair<int, int> span(int x, long long l, long long r) const {
        auto b = pos.begin() + start[x], e = pos.begin() + start[x + 1];
        return {int(lower_bound(b, e, l) - b), int(upper_bound(b, e, r) - b)};
    }

    // the first t entries of the Fenwick tree at f[s..], added up
    template <class V>
    static V pre(const vector<V>& f, int s, int t) {
        V res = 0;
        for (; t; t &= t - 1) res += f[s + t - 1];
        return res;
    }

    // the first t entries of the Fenwick tree at xr[s..], xored
    T preX(int s, int t) const {
        T res = 0;
        for (; t; t &= t - 1) res ^= xr[s + t - 1];
        return res;
    }

    // node x's Fenwick f over its positions in [l, r]
    template <class V>
    V in(const vector<V>& f, int x, long long l, long long r) const {
        auto [a, b] = span(x, l, r);
        return pre(f, start[x], b) - pre(f, start[x], a);
    }

    // the xor of node x's values at positions in [l, r]
    T inX(int x, long long l, long long r) const {
        auto [a, b] = span(x, l, r);
        return T(preX(start[x], b) ^ preX(start[x], a));
    }

    // Fenwick f added up over a[l..r]'s values with index < m (the O(log N) value nodes covering 0..m-1)
    template <class V>
    V below(long long l, long long r, int m, const vector<V>& f) const {
        V res = 0;
        for (int lo = size, hi = size + m; lo < hi; lo >>= 1, hi >>= 1) {
            if (lo & 1) res += in(f, lo++, l, r);
            if (hi & 1) res += in(f, --hi, l, r);
        }
        return res;
    }

    // the xor of a[l..r]'s values with index < m
    T belowX(long long l, long long r, int m) const {
        T res = 0;
        for (int lo = size, hi = size + m; lo < hi; lo >>= 1, hi >>= 1) {
            if (lo & 1) res ^= inX(lo++, l, r);
            if (hi & 1) res ^= inX(--hi, l, r);
        }
        return res;
    }

    // the index (into vals) of the k-th smallest of a[l..r]
    int kth(long long l, long long r, long long k) const {
        int x = 1;
        while (x < size) {
            auto [a, b] = span(2 * x, l, r);
            // how many of a[l..r] are in the left half
            long long c = pre(cnt, start[2 * x], b) - pre(cnt, start[2 * x], a);
            if (k <= c) x = 2 * x;
            else k -= c, x = 2 * x + 1;
        }
        return x - size;
    }

    // the sum of the k smallest of a[l..r]
    S first(long long l, long long r, long long k) const {
        if (k == 0) return 0;
        int x = 1;
        S res = 0;
        while (x < size) {
            int y = 2 * x, s = start[y];
            auto [a, b] = span(y, l, r);
            long long c = pre(cnt, s, b) - pre(cnt, s, a);
            if (k <= c) x = y;
            else res += pre(sm, s, b) - pre(sm, s, a), k -= c, x = y + 1;  // the whole left half is among them
        }
        return res + S(vals[x - size]) * k;
    }
};
