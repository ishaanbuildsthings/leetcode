// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/leftmostPrefixSumLtX-leftmostPrefixSumLteX-minPrefixSum-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeSum/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: getAll leftmostPrefixSumLtX leftmostPrefixSumLteX minPrefixSum pointAdd pointAssign pointChmax pointChmin pointGet rangeSum sumAll
// @data-structure-type: seg-tree
// @letters: same
// @complexities:
//   getAll: N
//   leftmostPrefixSumLtX: log(N)
//   leftmostPrefixSumLteX: log(N)
//   minPrefixSum: log(N)
//   pointAdd: log(N)
//   pointAssign: log(N)
//   pointChmax: log(N)
//   pointChmin: log(N)
//   pointGet: log(N)
//   rangeSum: log(N)
//   sumAll: log(N)
//   build: N
// @memory:
//   layout: 2n-iterative
//   node: sm[2*N] npre[2*N]
//   tags: none
//   other: none
//   note: leaves [n, 2n) hold each value's own aggregates

// Segment tree with composable aggregates (2N iterative): point updates and range queries in O(logN); each node keeps
// its sum, its min prefix sum over its range. All indices 0-based, ranges inclusive [l, r]; searches return -1 when
// nothing qualifies. Leaves tree[n..2n); a node used by a query or update is a perfect subtree of 2^s leaves (s = its
// level); an update rewrites a leaf, then its ancestors.
// T: int, long long, ...; sums are kept in S (long long for small T).
template <typename T>
struct SegTree {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    int n, h;
    vector<S> sm;
    vector<S> npre;

    // O(N) -- arr: the initial array (non-empty)
    explicit SegTree(const vector<T>& arr) : n((int)arr.size()), h(n ? 32 - __builtin_clz(n) : 0) {
        sm.assign(2 * n, 0);
        npre.assign(2 * n, 0);
        for (int i = 0; i < n; i++) setLeaf(n + i, arr[i]);
        for (int x = n - 1; x > 0; x--) pull(x);
    }

    // O(N) -- the whole array
    vector<T> getAll() const {
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = leaf(n + i);
        return out;
    }

    // O(logN) -- first i in [l, r] with a[l] + ... + a[i] < x, or -1 (a walk pruned by min prefix sums); needs
    // 0 <= l <= r < n, else throws out_of_range
    int leftmostPrefixSumLtX(int l, int r, T x) {
        if (l < 0 || l > r || r >= n) throw out_of_range("leftmostPrefixSumLtX: needs 0 <= l <= r < n");
        int ns[64]{}, ls[64]{}, c = cover(l, r, ns, ls);  // (zeroed: l <= r gives at least one node)
        S acc = 0;
        for (int i = 0; i < c; i++) {
            int t = ns[i];
            if (acc + npre[t] < S(x)) {
                while (t < n) {
                    if (acc + npre[2 * t] < S(x)) t = 2 * t;
                    else acc += sm[2 * t], t = 2 * t + 1;
                }
                return t - n;
            }
            acc += sm[t];
        }
        return -1;
    }

    // O(logN) -- first i in [l, r] with a[l] + ... + a[i] <= x, or -1 (a walk pruned by min prefix sums); needs
    // 0 <= l <= r < n, else throws out_of_range
    int leftmostPrefixSumLteX(int l, int r, T x) {
        if (l < 0 || l > r || r >= n) throw out_of_range("leftmostPrefixSumLteX: needs 0 <= l <= r < n");
        int ns[64]{}, ls[64]{}, c = cover(l, r, ns, ls);  // (zeroed: l <= r gives at least one node)
        S acc = 0;
        for (int i = 0; i < c; i++) {
            int t = ns[i];
            if (acc + npre[t] <= S(x)) {
                while (t < n) {
                    if (acc + npre[2 * t] <= S(x)) t = 2 * t;
                    else acc += sm[2 * t], t = 2 * t + 1;
                }
                return t - n;
            }
            acc += sm[t];
        }
        return -1;
    }

    // O(logN) -- min of a[l] + ... + a[i] over i in [l, r]; needs 0 <= l <= r < n, else throws out_of_range
    S minPrefixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("minPrefixSum: needs 0 <= l <= r < n");
        int ns[64]{}, ls[64]{}, c = cover(l, r, ns, ls);  // (zeroed: l <= r gives at least one node)
        S res = npre[ns[0]], acc = sm[ns[0]];
        for (int i = 1; i < c; i++) res = min(res, acc + npre[ns[i]]), acc += sm[ns[i]];
        return res;
    }

    // O(logN) -- a[i] += v; needs 0 <= i < n, else throws out_of_range
    void pointAdd(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointAdd: needs 0 <= i < n");
        int p = i + n;
        setLeaf(p, T(leaf(p) + v)), rebuild(p);
    }

    // O(logN) -- a[i] = v; needs 0 <= i < n, else throws out_of_range
    void pointAssign(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointAssign: needs 0 <= i < n");
        int p = i + n;
        setLeaf(p, v), rebuild(p);
    }

    // O(logN) -- a[i] = max(a[i], v); needs 0 <= i < n, else throws out_of_range
    void pointChmax(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointChmax: needs 0 <= i < n");
        int p = i + n;
        setLeaf(p, max(leaf(p), v)), rebuild(p);
    }

    // O(logN) -- a[i] = min(a[i], v); needs 0 <= i < n, else throws out_of_range
    void pointChmin(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointChmin: needs 0 <= i < n");
        int p = i + n;
        setLeaf(p, min(leaf(p), v)), rebuild(p);
    }

    // O(logN) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(int i) {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        int p = i + n;
        return leaf(p);
    }

    // O(logN) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeSum: needs 0 <= l <= r < n");
        S res = S(0);
        for (int lo = l + n, hi = r + n + 1; lo < hi; lo >>= 1, hi >>= 1) {
            if (lo & 1) res += sm[lo++];
            if (hi & 1) res += sm[--hi];
        }
        return res;
    }

    // O(log(N)) -- sum of the whole array a[0..n-1] (rangeSum(0, n - 1)); needs n >= 1, else throws out_of_range
    auto sumAll() {
        if (n < 1) throw out_of_range("sumAll: needs n >= 1");
        return rangeSum(0, n - 1);
    }

    // ---- internals ----

    void setLeaf(int p, T v) {  // leaf p holds v alone
        sm[p] = S(v), npre[p] = S(v);
    }

    T leaf(int p) const { return T(sm[p]); }  // the value at leaf p

    void pull(int x) {  // recompute node x from its children
        int a = 2 * x, b = 2 * x + 1;
        npre[x] = min(npre[a], sm[a] + npre[b]);
        sm[x] = sm[a] + sm[b];
    }

    void rebuild(int p) {  // recompute every ancestor of leaf p
        while (p > 1) p >>= 1, pull(p);
    }

    int cover(int l, int r, int* ns, int* ls) {  // the nodes covering a[l..r] left to right (ns) and their levels (ls)
        int c = 0, rc = 0, rn[32], rl[32];
        for (int lo = l + n, hi = r + n + 1, s = 0; lo < hi; lo >>= 1, hi >>= 1, s++) {
            if (lo & 1) ns[c] = lo++, ls[c++] = s;
            if (hi & 1) rn[rc] = --hi, rl[rc++] = s;
        }
        while (rc) rc--, ns[c] = rn[rc], ls[c++] = rl[rc];
        return c;
    }
};



// Template by https://github.com/ishaanbuildsthings
// @operations: rangeAddAp rangeMax rangeMin
// @data-structure-type: seg-tree
// @letters: same
// @complexities:
//   rangeAddAp: log(N)^2
//   rangeMax: log(N)^2
//   rangeMin: log(N)^2
//   build: N
// @memory:
//   layout: 2n-iterative
//   node: 2 sides * (p[2*N] q[2*N] vp[2*N] vq[2*N])
//   tags: 2 sides * (base[2*N] step[2*N])
//   other: none
//   note: leaves [n, 2n) hold p = q = index, vp = vq = value

// Segment tree of convex hulls (2N iterative): add an arithmetic progression to a range, range max, range min, all in
// O(logN^2) worst case, with steps of any sign. All indices 0-based, ranges inclusive [l, r].
//
// View a[i] as the point (i, a[i]). Adding a progression to a whole node tilts and shifts all its points together, so the
// same points stay on its upper hull. Each node stores only its bridge: the hull edge that crosses from its left child to
// its right child, as two indices p < q and their values vp, vq. Only partially covered nodes need a new bridge.
//
// There are two sides: side 0 keeps the upper hull of a (for max), side 1 keeps the upper hull of -a (for min).
//
// Tags are never pushed down. A node's bridge values include its own tag but not its ancestors' tags, so anything walking
// the tree adds up the tags it passes. Values must be integers: hull comparisons are exact and floats could misjudge them.
template <typename T>
struct SegTree2 {
    struct Side {
        vector<int> p, q;
        vector<T> vp, vq, base, step;
    };
    int n, h;
    Side sides[2];

    // O(N) -- arr: the initial array (non-empty, integers)
    explicit SegTree2(const vector<T>& arr) : n((int)arr.size()), h(n ? 32 - __builtin_clz(n) : 0) {
        if (n < 1) throw invalid_argument("SegTree2: needs a non-empty array");
        for (int side = 0; side < 2; side++) {
            auto& [p, q, vp, vq, base, step] = sides[side];
            p.assign(2 * n, 0);
            vp.assign(2 * n, 0);
            base.assign(2 * n, 0);
            step.assign(2 * n, 0);
            for (int i = 0; i < n; i++) {
                p[n + i] = i;
                vp[n + i] = side ? -arr[i] : arr[i];
            }
            q = p;
            vq = vp;
        }
        for (int s = 1; s <= h; s++) {
            for (int x = (n + (1 << s) - 1) >> s; x < (2 * n) >> s; x++) pull(x, s);
        }
    }

    // O(logN^2) -- a[l] += start, a[l + 1] += start + step, ..., a[r] += start + step * (r - l); step and start can have
    // any sign; needs 0 <= l <= r < n, else throws out_of_range
    void rangeAddAp(int l, int r, T step, T start) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAddAp: needs 0 <= l <= r < n");
        T base = start - step * l;  // index i gains base + step * i
        int ns[64], c = cover(l, r, ns);
        for (int i = 0; i < c; i++) apply(ns[i], base, step);

        // rebuild the bridges of nodes only partially covered by [l, r], bottom up
        int first = l + n, last = r + n;
        for (int s = 1; s <= h; s++) {
            int x = first >> s, y = last >> s;
            if ((x << s) < first || ((x + 1) << s) - 1 > last) pullIfPerfect(x, s);
            if (y != x && ((y + 1) << s) - 1 > last) pullIfPerfect(y, s);
        }
    }

    // O(logN^2) -- max of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    T rangeMax(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMax: needs 0 <= l <= r < n");
        return best(0, l, r);
    }

    // O(logN^2) -- min of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    T rangeMin(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMin: needs 0 <= l <= r < n");
        return -best(1, l, r);
    }

    // ---- internals ----

    void apply(int t, T addBase, T addStep) {  // index i in node t gains addBase + addStep * i
        for (auto& [p, q, vp, vq, base, step] : sides) {
            vp[t] += addBase + addStep * p[t];
            vq[t] += addBase + addStep * q[t];
            base[t] += addBase;
            step[t] += addStep;
            addBase = -addBase, addStep = -addStep;  // side 1 stores -a
        }
    }

    T best(int side, int l, int r) {  // max over a[l..r] of the values stored on this side
        auto& [p, q, vp, vq, base, step] = sides[side];
        T res = 0;
        int ns[64], c = cover(l, r, ns);
        for (int i = 0; i < c; i++) {
            int t = ns[i];
            // collect the tags waiting above t
            T accBase = 0, accStep = 0;
            for (int x = t >> 1; x; x >>= 1) accBase += base[x], accStep += step[x];
            // a rising bridge means the max is in the right child, otherwise it is in the left child
            while (t < n) {
                T accBaseBelow = accBase + base[t], accStepBelow = accStep + step[t];
                if (vq[t] - vp[t] + accStep * (q[t] - p[t]) > 0) t = 2 * t + 1;
                else t = 2 * t;
                accBase = accBaseBelow, accStep = accStepBelow;
            }
            T val = vp[t] + accBase + accStep * p[t];
            if (i == 0 || val > res) res = val;
        }
        return res;
    }

    void pullIfPerfect(int x, int s) {  // nodes that wrap around the array end are never used, so skip them
        if ((x << s) >= n && ((x + 1) << s) <= 2 * n) pull(x, s);
    }

    // O(s) -- recompute the bridges of node x at level s. Start with one cursor on each child. Every step compares the two
    // cursors' own bridges, rules out half of one cursor's points, and moves that cursor down, until both are leaves
    void pull(int x, int s) {
        int mid = ((2 * x + 1) << (s - 1)) - n;  // first index in the right child
        for (auto& [p, q, vp, vq, base, step] : sides) {
            int a = 2 * x, b = 2 * x + 1;
            T aBase = 0, aStep = 0, bBase = 0, bStep = 0;
            while (a < n || b < n) {
                // left cursor's bridge is (p1, y1) -> (p2, y2), right cursor's bridge is (p3, y3) -> (p4, y4)
                T p1 = p[a], p2 = q[a], p3 = p[b], p4 = q[b];
                T y2 = vq[a] + aBase + aStep * p2;
                T y3 = vp[b] + bBase + bStep * p3;
                T gapX = p3 - p2, gapY = y3 - y2;
                T dx1 = 0, dy1 = 0, dx2 = 0, dy2 = 0;

                int goA = -1, goB = -1;  // which child to move to: 0 left, 1 right, -1 stay
                if (a < n) {
                    dx1 = p2 - p1;
                    dy1 = y2 - (vp[a] + aBase + aStep * p1);
                    if (gapY * dx1 >= dy1 * gapX) goA = 0;  // point 3 is on or above the left bridge's line
                }
                if (goA == -1 && b < n) {
                    dx2 = p4 - p3;
                    dy2 = vq[b] + bBase + bStep * p4 - y3;
                    if (gapY * dx2 <= dy2 * gapX) goB = 1;  // point 2 is on or above the right bridge's line
                }
                if (goA == -1 && goB == -1) {
                    if (b >= n) goA = 1;
                    else if (a >= n) goB = 0;
                    // compare the heights of the two bridge lines at mid
                    else if ((y2 * dx1 + dy1 * (mid - p2)) * dx2 > (y3 * dx2 - dy2 * (p3 - mid)) * dx1) goA = 1;
                    else goB = 0;
                }

                if (goA != -1) {
                    aBase += base[a];
                    aStep += step[a];
                    a = 2 * a + goA;
                } else {
                    bBase += base[b];
                    bStep += step[b];
                    b = 2 * b + goB;
                }
            }

            int left = p[a], right = p[b];
            p[x] = left, q[x] = right;
            vp[x] = vp[a] + aBase + aStep * left + base[x] + step[x] * left;
            vq[x] = vp[b] + bBase + bStep * right + base[x] + step[x] * right;
        }
    }

    int cover(int l, int r, int* ns) {  // the O(logN) nodes covering a[l..r], in no particular order
        int c = 0;
        for (int lo = l + n, hi = r + n + 1; lo < hi; lo >>= 1, hi >>= 1) {
            if (lo & 1) ns[c++] = lo++;
            if (hi & 1) ns[c++] = --hi;
        }
        return c;
    }
};




using i128 = __int128;

void solve() {
    int n; cin >> n;

    vector<int> P(n);
    for (int i = 0; i < n; i++) cin >> P[i];
    vector<ll> D2(n - 2);
    for (int i = 0; i < n - 2; i++) cin >> D2[i];

    int minDiff = 1 - n;
    int maxDiff = n - 1;

    // for each of the valid differences (no dupes) we want to know the min and max of the perm array
    // each max above is max PF sum of d1
    // max below is min PF sum of d1

    set<ll> bans;
    vector<i128> d1Arr = {minDiff};
    for (auto v : D2) {
        d1Arr.push_back(d1Arr.back() + v);
    }

    SegTree<i128> seg(d1Arr);

    int m = d1Arr.size();
    vector<i128> minPf(m);
    vector<int> minIdx(m);
    for (int i = 0; i < m; i++) {
        minPf[i] = seg.minPrefixSum(i, m - 1);
        minIdx[i] = seg.leftmostPrefixSumLteX(i, m - 1, minPf[i]);
    }

    for (int i = 0; i < m; i++) {
        int idx = minIdx[i];
        int width = idx - i + 1;
        i128 mn = minPf[i];
        if (mn % width == 0) {
            bans.insert(-1 * (mn / width));
        }
    }

    vector<i128> P2 = {0};
    for (auto v : d1Arr) {
        P2.push_back(P2.back() + v);
    }

    SegTree2<i128> seg2(P2);

    vector<int> dArrs;

    for (int incs = 0; incs < maxDiff - minDiff + 1; incs++) {
        seg2.rangeAddAp(0, n - 1, incs, incs);
        if (bans.find(incs) != bans.end()) {
            seg2.rangeAddAp(0, n - 1, -incs, -incs);
            continue;
        }
        // everything in d1 arr is raised by this
        i128 mn = seg2.rangeMin(0, n - 1);
        i128 mx = seg2.rangeMax(0, n - 1);
        if (mx - mn + 1 == n) {
            dArrs.push_back(incs);
        }

        seg2.rangeAddAp(0, n - 1, -incs, -incs);
    }

    vector<ll> s(n);
    for (int i = 0; i < n; i++) s[i] = i + 1;

    for (auto inc : dArrs) {
        vector<ll> p = {0};
        for (auto x : d1Arr) {
            ll d = x + inc;
            p.push_back(d + p.back());
        }
        ll mn = *min_element(p.begin(), p.end());
        ll scale = -1 * mn + 1;
        for (auto& x : p) x += scale;
        vector<ll> sortedP = p;
        sort(sortedP.begin(), sortedP.end());
        if (sortedP == s) {
            for (auto x : p) cout << x << " ";
            cout << '\n';
            return;
        }
    }

    cout << -1 << '\n';
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int t; cin >> t;
    while (t--) solve();
}