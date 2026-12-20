// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/isSorted-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: getAll isSorted pointAdd pointAssign pointChmax pointChmin pointGet rangeAdd
// @data-structure-type: BIT
// @complexities:
//   getAll: N
//   isSorted: log64(N)
//   pointAdd: log(N)
//   pointAssign: log(N)
//   pointChmax: log(N)
//   pointChmin: log(N)
//   pointGet: log(N)
//   rangeAdd: log(N)
//   build: N
// @memory:
//   layout: none
//   node: tree[1*N]
//   tags: none
//   other: diff[1*N]
//   note: the set of drops is N / 64 + N / 4096 + ... 64-bit words (about N / 63)

// "Is a[l..r] sorted?" (non-decreasing: equal neighbors are fine) with range adds and point updates.
// A drop is an index i with a[i] > a[i + 1]. a[l..r] is sorted exactly when the first drop at or after l is at r or
// later.
// Adding to a whole range leaves every difference inside it alone: only the two at its ends change. So we keep the
// differences, in a Fenwick tree to read a value back, and the drops as a bitset with a bitset of its nonzero words
// above it, and so on (64 children per node). T: int, long long, ...
template <typename T>
struct RangeIsSortedRangeAdd {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    int n;
    vector<S> diff;  // diff[i] = a[i] - a[i - 1], diff[0] = a[0]; i - 1 is a drop iff diff[i] < 0
    vector<S> tree;  // Fenwick tree over diff
    vector<vector<unsigned long long>> levels;  // levels[0]: bit i is set iff i is a drop

    // O(N)
    explicit RangeIsSortedRangeAdd(const vector<T>& a) : n((int)a.size()), diff(a.size()), tree(a.size() + 1) {
        for (int size = n; ; size = (size + 63) / 64) {
            levels.emplace_back((size + 63) / 64);
            if (size <= 64) break;
        }
        for (int i = 0; i < n; i++) {
            diff[i] = i ? S(a[i]) - S(a[i - 1]) : S(a[i]);
            if (i && diff[i] < 0) setDrop(i - 1, true);
        }
        for (int node = 1; node <= n; node++) {
            tree[node] += diff[node - 1];
            int parent = node + (node & -node);
            if (parent <= n) tree[parent] += tree[node];
        }
    }

    // O(log64 N) -- is a[l..r] non-decreasing; needs 0 <= l <= r < n, else throws out_of_range
    bool isSorted(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("isSorted: needs 0 <= l <= r < n");
        return nextDrop(l) >= r;
    }

    // O(logN) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(int i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        S total = 0;
        for (int node = i + 1; node > 0; node &= node - 1) total += tree[node];
        return T(total);
    }

    // O(N) -- the whole array
    vector<T> getAll() const {
        vector<T> out(n);
        S total = 0;
        for (int i = 0; i < n; i++) total += diff[i], out[i] = T(total);
        return out;
    }

    // O(logN) -- a[i] += delta for i in [l, r]; needs 0 <= l <= r < n, else throws out_of_range
    void rangeAdd(int l, int r, const T& delta) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAdd: needs 0 <= l <= r < n");
        addToDiff(l, S(delta));
        if (r + 1 < n) addToDiff(r + 1, -S(delta));
    }

    // O(logN) -- a[i] = val; needs 0 <= i < n, else throws out_of_range
    void pointAssign(int i, const T& val) {
        if (i < 0 || i >= n) throw out_of_range("pointAssign: needs 0 <= i < n");
        S delta = S(val) - S(pointGet(i));
        addToDiff(i, delta);
        if (i + 1 < n) addToDiff(i + 1, -delta);
    }

    // O(logN) -- a[i] += delta; needs 0 <= i < n, else throws out_of_range
    void pointAdd(int i, const T& delta) {
        if (i < 0 || i >= n) throw out_of_range("pointAdd: needs 0 <= i < n");
        rangeAdd(i, i, delta);
    }

    // O(logN) -- a[i] = max(a[i], val); needs 0 <= i < n, else throws out_of_range
    void pointChmax(int i, const T& val) {
        if (i < 0 || i >= n) throw out_of_range("pointChmax: needs 0 <= i < n");
        if (pointGet(i) < val) pointAssign(i, val);
    }

    // O(logN) -- a[i] = min(a[i], val); needs 0 <= i < n, else throws out_of_range
    void pointChmin(int i, const T& val) {
        if (i < 0 || i >= n) throw out_of_range("pointChmin: needs 0 <= i < n");
        if (val < pointGet(i)) pointAssign(i, val);
    }

private:
    void addToDiff(int i, S delta) {
        diff[i] += delta;
        for (int node = i + 1; node <= n; node += node & -node) tree[node] += delta;
        if (i) setDrop(i - 1, diff[i] < 0);
    }

    void setDrop(int i, bool isDrop) {
        for (auto& level : levels) {
            unsigned long long& word = level[i >> 6];
            unsigned long long before = word, bit = 1ULL << (i & 63);
            word = isDrop ? word | bit : word & ~bit;
            if ((before != 0) == (word != 0)) return;  // the level above already says the right thing
            i >>= 6;
        }
    }

    int nextDrop(int i) const {  // the first drop at an index >= i, or n if there is none
        for (int h = 0; h < (int)levels.size() && (i >> 6) < (int)levels[h].size(); h++) {
            unsigned long long rest = levels[h][i >> 6] >> (i & 63);
            if (rest) {
                i += __builtin_ctzll(rest);
                while (h--) i = i * 64 + __builtin_ctzll(levels[h][i]);  // down to the first one under it
                return i;
            }
            i = (i >> 6) + 1;
        }
        return n;
    }
};
