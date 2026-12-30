// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/generic-trees/GenericLazyTreeBoth.complex.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// FAST MODE (this is the only C++ version): sanitizers are skipped inside this template, so a bad access in it goes
// unreported. To turn that off (say, when debugging with sanitizers), put this line above the template:
//   #define LEETCODE_NO_SANITIZE
// Without sanitizers (Codeforces, a plain -O2 build) it changes nothing. It needs GCC or Clang.
#ifdef __SSE2__
#include <immintrin.h>
#endif

// LEETCODE_NO_SANITIZE skips sanitizers in a function. It only changes anything where sanitizers run, like LeetCode: on
// Codeforces it compiles and does nothing.
// This template already uses it. To go further, put it on the one function with your hot loop:
//   LEETCODE_NO_SANITIZE long long maxSum(vector<int>& nums, int k) {
// A lambda needs its own: [&](int x) LEETCODE_NO_SANITIZE { ... }. It does not carry into anything that function calls.
// Inside a marked function use raw pointers and plain comparisons, not vector[] and min / max, or it can get slower.
// Bad memory accesses in a marked function go unreported.
#ifndef LEETCODE_NO_SANITIZE
#define LEETCODE_NO_SANITIZE __attribute__((no_sanitize("address"), no_sanitize("undefined")))
#endif
#define LEETCODE_NO_SANITIZE_INLINE LEETCODE_NO_SANITIZE __attribute__((always_inline)) inline

// A vector whose [] and size() always inline, even with sanitizers skipped (libstdc++ only; elsewhere a plain vector)
template <typename U>
struct HotVector : vector<U> {
    using vector<U>::vector;
#ifdef __GLIBCXX__
    LEETCODE_NO_SANITIZE_INLINE typename vector<U>::reference operator[](size_t i) { return this->_M_impl._M_start[i]; }
    LEETCODE_NO_SANITIZE_INLINE typename vector<U>::const_reference operator[](size_t i) const {
        return this->_M_impl._M_start[i];
    }
    LEETCODE_NO_SANITIZE_INLINE size_t size() const { return size_t(this->_M_impl._M_finish - this->_M_impl._M_start); }
#endif
};

// WHAT YOU FILL IN. Fast mode covers these functions too (each one starts with LEETCODE_NO_SANITIZE): sanitizers are
// skipped in them, so a bad access in one goes unreported. The #define in the FAST MODE note above turns that off for
// them as well. Any helper they call needs LEETCODE_NO_SANITIZE too, and so does a constructor of your data or tag
// struct.

// a node's raw value, e.g. long long, char, pair, struct, ...
using NodeVal = char;

// what a stretch of nodes is summed up as
struct NodeData {
    // int cnt[26];  // how many of each letter
    // char first, last;  // the letters at the two ends
    // int len;
    // LEETCODE_NO_SANITIZE NodeData() {  // can make an empty constructor which runs every time one is made
    //     for (int c = 0; c < 26; c++) cnt[c] = 0;  // (the other fields are always set before they're read)
    // }
};

// a pending update to every node of a stretch
// We never need to worry about initializing empty tags or anything, these tags come in via the update calls or when
// pushed down from parents
struct NodeTag {
    // bool assign;  // every node becomes letter, if set
    // char letter;
    // int shift;  // then every letter moves this many places on, z wrapping to a (0..25; 0 = none)
};

// the data of one node (node: its label)
LEETCODE_NO_SANITIZE NodeData nodeLeaf(const NodeVal& v, int node) {
    // NodeData res;
    // res.cnt[v - 'a'] = 1;
    // res.first = res.last = v;
    // res.len = 1;
    // return res;
}

// two stretches that sit next to each other, joined into one: left is the one read first, right the one read straight
// after it. Left and right are about reading order only, not about up or down in the tree. The template calls this on
// any two neighbouring stretches (inside its segment tree, and when it puts the pieces of a path together), and where a
// path walks up a stretch it has already turned that stretch around with nodeReverse
LEETCODE_NO_SANITIZE NodeData nodeCombine(const NodeData& left, const NodeData& right) {
    // NodeData res;
    // for (int c = 0; c < 26; c++) res.cnt[c] = left.cnt[c] + right.cnt[c];
    // res.first = left.first, res.last = right.last;
    // res.len = left.len + right.len;
    // return res;
}

// the data of the same stretch read backwards
LEETCODE_NO_SANITIZE NodeData nodeReverse(NodeData data) {
    // This is NOT mutating since data is taken by value in the arg, we can also just make a new one if needed
    // swap(data.first, data.last);  // (read backwards, the two ends trade places)
    // return data;
}

// return new data: this data after tag is applied to it. This function is never called with a tag that never existed,
// but tags can have things like pending false values or pending no-ops (for instance two lazy bools canceling) and we
// still need to check for this and no-op (could just return the original data)
LEETCODE_NO_SANITIZE NodeData nodeApply(NodeData data, const NodeTag& tag) {
    // This is NOT mutating since data is taken by value in the arg, we can also just make a new one if needed
    // if (tag.assign) {
    //     for (int c = 0; c < 26; c++) data.cnt[c] = 0;
    //     data.cnt[tag.letter - 'a'] = data.len;
    //     data.first = data.last = tag.letter;
    // }
    // if (tag.shift) {
    //     rotate(data.cnt, data.cnt + 26 - tag.shift, data.cnt + 26);  // (letter c's count moves to c + shift)
    //     data.first = 'a' + (data.first - 'a' + tag.shift) % 26;
    //     data.last = 'a' + (data.last - 'a' + tag.shift) % 26;
    // }
    // return data;
}

// one tag that does what old does and then what newer does. Only ever called with two real tags: old is already waiting
// at a slot when newer arrives there (the first tag to reach a slot is just stored as it is)
LEETCODE_NO_SANITIZE NodeTag nodeCompose(NodeTag old, const NodeTag& newer) {
    // This is NOT mutating since old is taken by value in the arg, we can also just make a new tag if needed
    // if (newer.assign) return newer;  // (a later assign wipes out everything before it)
    // old.shift = (old.shift + newer.shift) % 26;  // (shifts add up, still after old's assign if it had one)
    // return old;
}

// ---- walks: nodeOk, the condition nodeFirstFailOnPath / nodeFirstFailUp test (the site's walks checkbox) ----
// What you pass to nodeFirstFailOnPath / nodeFirstFailUp as x (e.g. long long, pair, struct, ...).
using NodeOkArg = pair<char, int>;  // (the letter, k)

// The condition the walks test. data: the combined NodeData of the nodes a walk has passed so far (from where it
// started, in walking order), the same NodeData nodePathQuery returns. x: what you passed to the walk (a bound, a k, a
// budget, ...). As the path grows, nodeOk must hold for a while and then fail for good.
LEETCODE_NO_SANITIZE bool nodeOk(const NodeData& data, const NodeOkArg& x) {
    // return data.cnt[x.first - 'a'] < x.second;  // (fewer than k of the letter so far: the walks stop at the k-th)
}
// ---- end of walks ----

// an edge's raw weight, e.g. long long, char, pair, struct, ...
using EdgeVal = char;

// what a stretch of edges is summed up as
struct EdgeData {
    // int cnt[26];  // how many of each letter
    // char first, last;  // the letters at the two ends
    // int len;
    // LEETCODE_NO_SANITIZE EdgeData() {  // can make an empty constructor which runs every time one is made
    //     for (int c = 0; c < 26; c++) cnt[c] = 0;  // (the other fields are always set before they're read)
    // }
};

// a pending update to every edge of a stretch
// We never need to worry about initializing empty tags or anything, these tags come in via the update calls or when
// pushed down from parents
struct EdgeTag {
    // bool assign;  // every edge becomes letter, if set
    // char letter;
    // int shift;  // then every letter moves this many places on, z wrapping to a (0..25; 0 = none)
};

// the data of one edge (a and b: its two ends, a the one nearer the root)
LEETCODE_NO_SANITIZE EdgeData edgeLeaf(const EdgeVal& w, int a, int b) {
    // EdgeData res;
    // res.cnt[w - 'a'] = 1;
    // res.first = res.last = w;
    // res.len = 1;
    // return res;
}

// two stretches that sit next to each other, joined into one: left is the one read first, right the one read straight
// after it. Left and right are about reading order only, not about up or down in the tree. The template calls this on
// any two neighbouring stretches (inside its segment tree, and when it puts the pieces of a path together), and where a
// path walks up a stretch it has already turned that stretch around with edgeReverse
LEETCODE_NO_SANITIZE EdgeData edgeCombine(const EdgeData& left, const EdgeData& right) {
    // EdgeData res;
    // for (int c = 0; c < 26; c++) res.cnt[c] = left.cnt[c] + right.cnt[c];
    // res.first = left.first, res.last = right.last;
    // res.len = left.len + right.len;
    // return res;
}

// the data of the same stretch read backwards
LEETCODE_NO_SANITIZE EdgeData edgeReverse(EdgeData data) {
    // This is NOT mutating since data is taken by value in the arg, we can also just make a new one if needed
    // swap(data.first, data.last);  // (read backwards, the two ends trade places)
    // return data;
}

// return new data: this data after tag is applied to it. This function is never called with a tag that never existed,
// but tags can have things like pending false values or pending no-ops (for instance two lazy bools canceling) and we
// still need to check for this and no-op (could just return the original data)
LEETCODE_NO_SANITIZE EdgeData edgeApply(EdgeData data, const EdgeTag& tag) {
    // This is NOT mutating since data is taken by value in the arg, we can also just make a new one if needed
    // if (tag.assign) {
    //     for (int c = 0; c < 26; c++) data.cnt[c] = 0;
    //     data.cnt[tag.letter - 'a'] = data.len;
    //     data.first = data.last = tag.letter;
    // }
    // if (tag.shift) {
    //     rotate(data.cnt, data.cnt + 26 - tag.shift, data.cnt + 26);  // (letter c's count moves to c + shift)
    //     data.first = 'a' + (data.first - 'a' + tag.shift) % 26;
    //     data.last = 'a' + (data.last - 'a' + tag.shift) % 26;
    // }
    // return data;
}

// one tag that does what old does and then what newer does. Only ever called with two real tags: old is already waiting
// at a slot when newer arrives there (the first tag to reach a slot is just stored as it is)
LEETCODE_NO_SANITIZE EdgeTag edgeCompose(EdgeTag old, const EdgeTag& newer) {
    // This is NOT mutating since old is taken by value in the arg, we can also just make a new tag if needed
    // if (newer.assign) return newer;  // (a later assign wipes out everything before it)
    // old.shift = (old.shift + newer.shift) % 26;  // (shifts add up, still after old's assign if it had one)
    // return old;
}

// ---- walks: edgeOk, the condition edgeFirstFailOnPath / edgeFirstFailUp test (the site's walks checkbox) ----
// What you pass to edgeFirstFailOnPath / edgeFirstFailUp as x (e.g. long long, pair, struct, ...).
using EdgeOkArg = pair<char, int>;  // (the letter, k)

// The condition the walks test. data: the combined EdgeData of the edges a walk has passed so far (from where it
// started, in walking order), the same EdgeData edgePathQuery returns. x: what you passed to the walk (a bound, a k, a
// budget, ...). As the path grows, edgeOk must hold for a while and then fail for good.
LEETCODE_NO_SANITIZE bool edgeOk(const EdgeData& data, const EdgeOkArg& x) {
    // return data.cnt[x.first - 'a'] < x.second;  // (fewer than k of the letter so far: the walks stop at the k-th)
}
// ---- end of walks ----

// A lazy segment tree with no identity value: has[k] says whether slot k covers anything, tagged[k] whether lz[k] is
// waiting for slot k's two children. data: one item per leaf, in order
struct NodeSeg {
    int n = 0, cap = 1, lg = 0;
    HotVector<NodeData> t;
    HotVector<NodeTag> lz;
    HotVector<char> has, tagged;

    void build(const vector<NodeData>& data) {
        n = (int)data.size();
        while (cap < n) cap *= 2, lg++;
        t.assign(2 * cap, NodeData());
        lz.assign(cap, NodeTag());
        has.assign(2 * cap, 0);
        tagged.assign(cap, 0);
        for (int i = 0; i < n; i++) t[cap + i] = data[i], has[cap + i] = 1;
        for (int k = cap - 1; k >= 1; k--) pull(k);
    }

    // (the padding is a suffix, so a slot with an empty right child is just its left child)
    LEETCODE_NO_SANITIZE void pull(int k) {
        has[k] = has[2 * k];
        if (has[2 * k + 1]) t[k] = nodeCombine(t[2 * k], t[2 * k + 1]);
        else if (has[2 * k]) t[k] = t[2 * k];
    }

    LEETCODE_NO_SANITIZE void applyAt(int k, const NodeTag& tag) {
        if (!has[k]) return;
        t[k] = nodeApply(t[k], tag);
        if (k < cap) {
            if (tagged[k]) lz[k] = nodeCompose(lz[k], tag);
            else lz[k] = tag, tagged[k] = 1;
        }
    }

    LEETCODE_NO_SANITIZE void push(int k) {
        if (!tagged[k]) return;
        applyAt(2 * k, lz[k]);
        applyAt(2 * k + 1, lz[k]);
        tagged[k] = 0;
    }

    // hands down the tags above the leaf range [l, r) (l and r already offset by cap)
    LEETCODE_NO_SANITIZE void pushAbove(int l, int r) {
        for (int i = lg; i >= 1; i--) {
            if (((l >> i) << i) != l) push(l >> i);
            if (((r >> i) << i) != r) push((r - 1) >> i);
        }
    }

    // the data of item i
    LEETCODE_NO_SANITIZE NodeData get(int i) {
        int k = cap + i;
        for (int j = lg; j >= 1; j--) push(k >> j);
        return t[k];
    }

    // every item, in order (hands every waiting tag down first)
    LEETCODE_NO_SANITIZE vector<NodeData> getAll() {
        for (int k = 1; k < cap; k++) push(k);
        vector<NodeData> res(n);
        for (int i = 0; i < n; i++) res[i] = t[cap + i];
        return res;
    }

    // item i becomes data
    LEETCODE_NO_SANITIZE void set(int i, const NodeData& data) {
        int k = cap + i;
        for (int j = lg; j >= 1; j--) push(k >> j);
        t[k] = data;
        for (int j = 1; j <= lg; j++) pull(k >> j);
    }

    // items l..r joined in order (needs l <= r)
    LEETCODE_NO_SANITIZE NodeData query(int l, int r) {
        l += cap, r += cap + 1;
        pushAbove(l, r);
        NodeData sl = NodeData(), sr = NodeData();  // (set before they are read: hl and hr say when)
        bool hl = false, hr = false;
        for (; l < r; l >>= 1, r >>= 1) {
            if (l & 1) sl = hl ? nodeCombine(sl, t[l]) : t[l], hl = true, l++;
            if (r & 1) --r, sr = hr ? nodeCombine(t[r], sr) : t[r], hr = true;
        }
        if (!hl) return sr;
        if (!hr) return sl;
        return nodeCombine(sl, sr);
    }

    // tag applied to every one of items l..r (needs l <= r)
    LEETCODE_NO_SANITIZE void update(int l, int r, const NodeTag& tag) {
        l += cap, r += cap + 1;
        pushAbove(l, r);
        for (int a = l, b = r; a < b; a >>= 1, b >>= 1) {
            if (a & 1) applyAt(a++, tag);
            if (b & 1) applyAt(--b, tag);
        }
        for (int i = 1; i <= lg; i++) {
            if (((l >> i) << i) != l) pull(l >> i);
            if (((r >> i) << i) != r) pull((r - 1) >> i);
        }
    }

    // ---- walks: walk, what the first-fail walks use (the site's walks checkbox) ----
    // Slot k joined onto acc, if nodeOk still holds then (any: whether acc holds anything yet).
    LEETCODE_NO_SANITIZE bool absorb(int k, NodeData& acc, bool& any, const NodeOkArg& x, bool backwards) {
        NodeData piece = backwards ? nodeReverse(t[k]) : t[k];
        NodeData cand = any ? nodeCombine(acc, piece) : piece;
        if (!nodeOk(cand, x)) return false;
        acc = cand, any = true;
        return true;
    }

    // Items l..r one at a time (r down to l when backwards, each read with nodeReverse then), joined onto acc: the
    // first item where nodeOk(acc joined with the items so far, x) is false, or -1 (acc is then joined with every item)
    LEETCODE_NO_SANITIZE int walk(int l, int r, NodeData& acc, bool& any, const NodeOkArg& x, bool backwards) {
        pushAbove(l + cap, r + cap + 1);
        int slots[64], right[32], m = 0, nr = 0;  // the slots that exactly cover l..r, in position order
        for (int a = l + cap, b = r + cap + 1; a < b; a >>= 1, b >>= 1) {
            if (a & 1) slots[m++] = a++;
            if (b & 1) right[nr++] = --b;
        }
        while (nr) slots[m++] = right[--nr];
        if (backwards) reverse(slots, slots + m);
        for (int i = 0; i < m; i++) {
            int k = slots[i];
            if (absorb(k, acc, any, x, backwards)) continue;  // all of slot k passes: take it whole
            while (k < cap) {  // nodeOk fails somewhere inside slot k: find where
                push(k);
                k = backwards ? 2 * k + 1 : 2 * k;  // its first half, in walking order
                if (absorb(k, acc, any, x, backwards)) k ^= 1;  // (the first half passes: the failure is in the second)
            }
            return k - cap;
        }
        return -1;
    }
    // ---- end of walks ----
};

// A lazy segment tree with no identity value: has[k] says whether slot k covers anything, tagged[k] whether lz[k] is
// waiting for slot k's two children. data: one item per leaf, in order
struct EdgeSeg {
    int n = 0, cap = 1, lg = 0;
    HotVector<EdgeData> t;
    HotVector<EdgeTag> lz;
    HotVector<char> has, tagged;

    void build(const vector<EdgeData>& data) {
        n = (int)data.size();
        while (cap < n) cap *= 2, lg++;
        t.assign(2 * cap, EdgeData());
        lz.assign(cap, EdgeTag());
        has.assign(2 * cap, 0);
        tagged.assign(cap, 0);
        for (int i = 0; i < n; i++) t[cap + i] = data[i], has[cap + i] = 1;
        for (int k = cap - 1; k >= 1; k--) pull(k);
    }

    // (the padding is a suffix, so a slot with an empty right child is just its left child)
    LEETCODE_NO_SANITIZE void pull(int k) {
        has[k] = has[2 * k];
        if (has[2 * k + 1]) t[k] = edgeCombine(t[2 * k], t[2 * k + 1]);
        else if (has[2 * k]) t[k] = t[2 * k];
    }

    LEETCODE_NO_SANITIZE void applyAt(int k, const EdgeTag& tag) {
        if (!has[k]) return;
        t[k] = edgeApply(t[k], tag);
        if (k < cap) {
            if (tagged[k]) lz[k] = edgeCompose(lz[k], tag);
            else lz[k] = tag, tagged[k] = 1;
        }
    }

    LEETCODE_NO_SANITIZE void push(int k) {
        if (!tagged[k]) return;
        applyAt(2 * k, lz[k]);
        applyAt(2 * k + 1, lz[k]);
        tagged[k] = 0;
    }

    // hands down the tags above the leaf range [l, r) (l and r already offset by cap)
    LEETCODE_NO_SANITIZE void pushAbove(int l, int r) {
        for (int i = lg; i >= 1; i--) {
            if (((l >> i) << i) != l) push(l >> i);
            if (((r >> i) << i) != r) push((r - 1) >> i);
        }
    }

    // the data of item i
    LEETCODE_NO_SANITIZE EdgeData get(int i) {
        int k = cap + i;
        for (int j = lg; j >= 1; j--) push(k >> j);
        return t[k];
    }

    // every item, in order (hands every waiting tag down first)
    LEETCODE_NO_SANITIZE vector<EdgeData> getAll() {
        for (int k = 1; k < cap; k++) push(k);
        vector<EdgeData> res(n);
        for (int i = 0; i < n; i++) res[i] = t[cap + i];
        return res;
    }

    // item i becomes data
    LEETCODE_NO_SANITIZE void set(int i, const EdgeData& data) {
        int k = cap + i;
        for (int j = lg; j >= 1; j--) push(k >> j);
        t[k] = data;
        for (int j = 1; j <= lg; j++) pull(k >> j);
    }

    // items l..r joined in order (needs l <= r)
    LEETCODE_NO_SANITIZE EdgeData query(int l, int r) {
        l += cap, r += cap + 1;
        pushAbove(l, r);
        EdgeData sl = EdgeData(), sr = EdgeData();  // (set before they are read: hl and hr say when)
        bool hl = false, hr = false;
        for (; l < r; l >>= 1, r >>= 1) {
            if (l & 1) sl = hl ? edgeCombine(sl, t[l]) : t[l], hl = true, l++;
            if (r & 1) --r, sr = hr ? edgeCombine(t[r], sr) : t[r], hr = true;
        }
        if (!hl) return sr;
        if (!hr) return sl;
        return edgeCombine(sl, sr);
    }

    // tag applied to every one of items l..r (needs l <= r)
    LEETCODE_NO_SANITIZE void update(int l, int r, const EdgeTag& tag) {
        l += cap, r += cap + 1;
        pushAbove(l, r);
        for (int a = l, b = r; a < b; a >>= 1, b >>= 1) {
            if (a & 1) applyAt(a++, tag);
            if (b & 1) applyAt(--b, tag);
        }
        for (int i = 1; i <= lg; i++) {
            if (((l >> i) << i) != l) pull(l >> i);
            if (((r >> i) << i) != r) pull((r - 1) >> i);
        }
    }

    // ---- walks: walk, what the first-fail walks use (the site's walks checkbox) ----
    // Slot k joined onto acc, if edgeOk still holds then (any: whether acc holds anything yet).
    LEETCODE_NO_SANITIZE bool absorb(int k, EdgeData& acc, bool& any, const EdgeOkArg& x, bool backwards) {
        EdgeData piece = backwards ? edgeReverse(t[k]) : t[k];
        EdgeData cand = any ? edgeCombine(acc, piece) : piece;
        if (!edgeOk(cand, x)) return false;
        acc = cand, any = true;
        return true;
    }

    // Items l..r one at a time (r down to l when backwards, each read with edgeReverse then), joined onto acc: the
    // first item where edgeOk(acc joined with the items so far, x) is false, or -1 (acc is then joined with every item)
    LEETCODE_NO_SANITIZE int walk(int l, int r, EdgeData& acc, bool& any, const EdgeOkArg& x, bool backwards) {
        pushAbove(l + cap, r + cap + 1);
        int slots[64], right[32], m = 0, nr = 0;  // the slots that exactly cover l..r, in position order
        for (int a = l + cap, b = r + cap + 1; a < b; a >>= 1, b >>= 1) {
            if (a & 1) slots[m++] = a++;
            if (b & 1) right[nr++] = --b;
        }
        while (nr) slots[m++] = right[--nr];
        if (backwards) reverse(slots, slots + m);
        for (int i = 0; i < m; i++) {
            int k = slots[i];
            if (absorb(k, acc, any, x, backwards)) continue;  // all of slot k passes: take it whole
            while (k < cap) {  // edgeOk fails somewhere inside slot k: find where
                push(k);
                k = backwards ? 2 * k + 1 : 2 * k;  // its first half, in walking order
                if (absorb(k, acc, any, x, backwards)) k ^= 1;  // (the first half passes: the failure is in the second)
            }
            return k - cap;
        }
        return -1;
    }
    // ---- end of walks ----
};

// Tree tree(edges, root, vals);
//
// edges: the tree's n - 1 edges with their weights, vector<vector<int>> (vector<vector<long long>> works too). Whether
//        nodes are 0..n-1 or 1..n is detected automatically from the edge list (smallest label is 0 -> 0..n-1,
//        otherwise 1..n; with no edges, from root)
//   {{a, b, w}, ...}     e.g. {{0, 1, 5}, {1, 2, 7}}
//        A weight is read from its edge's third number and kept as an EdgeVal.
// root: the root node (required), e.g. 0 or 1.
// vals: the node values, vector<NodeVal>, vals[node] is node's value
//   nodes 0..n-1: size n        e.g. n = 3: {10, 20, 30}         node 0 -> 10
//   nodes 1..n:   size n + 1    e.g. n = 3: {0, 10, 20, 30}      vals[0] is ignored, node 1 -> 10
//
//   Tree tree({{0, 1, 5}, {1, 2, 7}}, 0, {10, 20, 30});       // nodes 0..2, rooted at 0
//   Tree tree({{1, 2, 5}, {2, 3, 7}}, 1, {0, 10, 20, 30});    // nodes 1..3, rooted at 1
//
// The node... ops act on the node values and the edge... ops on the edge weights: the two never affect each other. For
// nodes, a path a..b includes both a and b. An edge is named by its two ends in either order: (a, b) and (b, a) are the
// same edge. For edges, a path a..b covers the edges between a and b, and a subtree covers the edges below node. A
// query with no edges to join (the path from a node to itself, the edges below a leaf) throws out_of_range: there is no
// identity value to return. An update there does nothing. Nodes go in and come out with your labels, -1 means "none",
// and a label that is not in the tree throws out_of_range. Nothing recurses, so a 10^6-node chain is fine.
//
// How it works: one heavy-light pass gives every node a position, so that each heavy chain and each subtree is one
// stretch of positions (pos[node] .. pos[node] + sz[node] - 1). A segment tree over the positions keeps, for each of
// its slots, the data of the nodes (nodeSeg) or of the edges (edgeSeg) under it joined in position order (an edge sits
// at its lower end's position, so the root's position holds none and the edges are items 0 .. n - 2). A subtree is one
// stretch, and a path a..b is O(log n) stretches, one per chain it crosses: the ones on a's side are read backwards,
// which is what the reverse function is for. Nothing here needs an identity value: a slot that covers nothing is marked
// as such and left out, and a path's pieces are joined starting from the first one; a tag waits at the O(log n) slots
// that cover a stretch until something below one of them is needed, and a slot with no tag waiting is marked as such
// too.
struct Tree {
    int n, lo, hi, root;  // nodes are lo..hi
    // by node label: parent (-1 for the root), depth, subtree size, top of its chain, position
    HotVector<int> par, dep, sz, head, pos;
    HotVector<int> order;  // order[pos[v]] = v
    // depthPos[depthStart[d] .. depthStart[d + 1]) = the positions of the nodes at depth d, increasing
    HotVector<int> depthStart, depthPos;
    NodeSeg nodeSeg;  // each node's data, at its position
    // each edge's data: the edge above the node at position p is item p - 1 (position 0 is the root: no edge)
    EdgeSeg edgeSeg;

    // O(n) -- builds the layout and the segment trees; throws invalid_argument when the edges are not one tree on nodes
    // 0..n-1 or 1..n, or vals has the wrong length or an edge has no weight
    template <typename E = int>
    Tree(const vector<vector<E>>& edges, int root, const vector<NodeVal>& vals) : root(root) {
        n = (int)edges.size() + 1;
        long long least = root;
        if (!edges.empty()) {
            least = LLONG_MAX;
            for (const auto& e : edges) {
                if (e.size() != 2 && e.size() != 3)
                    throw invalid_argument("Tree: every edge needs 2 or 3 numbers, {a, b} or {a, b, w}");
                least = min({least, (long long)e[0], (long long)e[1]});
            }
        }
        if (least != 0 && least != 1)
            throw invalid_argument("Tree: nodes must be labeled 0..n-1 or 1..n, but the smallest label is " +
                                   to_string(least));
        lo = (int)least, hi = lo + n - 1;
        string nodes = to_string(lo) + ".." + to_string(hi);
        if (root < lo || root > hi)
            throw invalid_argument("Tree: root must be one of the nodes " + nodes + ", got " + to_string(root));
        int size = hi + 1;

        // the neighbors of v are adj[start[v] .. start[v + 1])
        vector<int> start(size + 1, 0), adj(2 * (n - 1));
        for (const auto& e : edges) {
            if ((long long)e[0] > hi || (long long)e[1] > hi)
                throw invalid_argument("Tree: " + to_string(n - 1) + " edges means the nodes are " + nodes +
                                       ", got the edge (" + to_string(e[0]) + ", " + to_string(e[1]) + ")");
            start[e[0] + 1]++, start[e[1] + 1]++;
        }
        for (int v = 0; v < size; v++) start[v + 1] += start[v];
        vector<int> at(start.begin(), start.end() - 1);
        for (const auto& e : edges) {
            int a = (int)e[0], b = (int)e[1];
            adj[at[a]++] = b, adj[at[b]++] = a;
        }

        // parents and depths, top down (par is -2 until a node is reached)
        par.assign(size, -2), dep.assign(size, 0);
        vector<int> bfs(n);
        int reached = 0;
        par[root] = -1, bfs[reached++] = root;
        for (int i = 0; i < reached; i++) {
            int v = bfs[i];
            for (int k = start[v]; k < start[v + 1]; k++) {
                int u = adj[k];
                if (par[u] == -2) par[u] = v, dep[u] = dep[v] + 1, bfs[reached++] = u;
            }
        }
        if (reached != n)
            throw invalid_argument("Tree: the edges do not form one tree (some node cannot be reached from root)");

        // subtree sizes bottom up, then each node's heavy child (the one with the biggest subtree)
        sz.assign(size, 1);
        for (int i = n - 1; i > 0; i--) sz[par[bfs[i]]] += sz[bfs[i]];
        vector<int> heavy(size, -1);
        for (int i = 1; i < n; i++) {
            int v = bfs[i], p = par[v];
            if (heavy[p] == -1 || sz[v] > sz[heavy[p]]) heavy[p] = v;
        }

        // positions: a preorder that always steps into the heavy child first, so a heavy chain is one stretch
        head.assign(size, 0), pos.assign(size, 0), order.assign(n, 0);
        vector<int> todo = {root};
        todo.reserve(n);
        head[root] = root;
        int t = 0;
        while (!todo.empty()) {
            int v = todo.back();
            todo.pop_back();
            pos[v] = t, order[t++] = v;
            int h = heavy[v], p = par[v];
            for (int k = start[v]; k < start[v + 1]; k++) {
                int u = adj[k];
                if (u != p && u != h) head[u] = u, todo.push_back(u);
            }
            if (h != -1) head[h] = head[v], todo.push_back(h);  // pushed last, so it is popped next
        }

        int maxDep = dep[bfs[n - 1]];
        depthStart.assign(maxDep + 2, 0), depthPos.assign(n, 0);
        for (int i = 0; i < n; i++) depthStart[dep[bfs[i]] + 1]++;
        for (int d = 0; d <= maxDep; d++) depthStart[d + 1] += depthStart[d];
        vector<int> slot(depthStart.begin(), depthStart.end() - 1);
        for (int i = 0; i < n; i++) depthPos[slot[dep[order[i]]]++] = i;

        if ((int)vals.size() != hi + 1)
            throw invalid_argument("Tree: vals[node] is node's value, so nodes " + nodes + " need vals.size() = " +
                                   to_string(hi + 1) + ", got " + to_string(vals.size()));
        vector<NodeData> nodeData(n);
        for (int i = 0; i < n; i++) nodeData[i] = nodeLeaf(vals[order[i]], order[i]);
        nodeSeg.build(nodeData);
        for (const auto& e : edges)
            if (e.size() != 3) throw invalid_argument("Tree: every edge needs its weight here, {a, b, w}");
        vector<EdgeVal> above(hi + 1);  // above[v]: the weight of the edge above v (the root has none)
        for (const auto& e : edges) {
            int a = (int)e[0], b = (int)e[1];
            above[par[a] == b ? a : b] = (EdgeVal)e[2];
        }
        vector<EdgeData> edgeData(n - 1);
        for (int i = 1; i < n; i++) edgeData[i - 1] = edgeLeaf(above[order[i]], par[order[i]], order[i]);
        edgeSeg.build(edgeData);
    }

    // O(log n) -- the data of node alone
    LEETCODE_NO_SANITIZE NodeData nodeGet(int node) {
        if (node < lo || node > hi) bad("nodeGet");
        return nodeSeg.get(pos[node]);
    }

    // O(log n) -- the value of node becomes val
    LEETCODE_NO_SANITIZE void nodeAssign(int node, const NodeVal& val) {
        if (node < lo || node > hi) bad("nodeAssign");
        nodeSeg.set(pos[node], nodeLeaf(val, node));
    }

    // O(log n) -- tag applied to node
    LEETCODE_NO_SANITIZE void nodeUpdate(int node, const NodeTag& tag) {
        if (node < lo || node > hi) bad("nodeUpdate");
        int p = pos[node];
        nodeSeg.update(p, p, tag);
    }

    // O(n) -- every node's data, shaped like vals: res[node] is node's data (res[0] unused when nodes are 1..n)
    LEETCODE_NO_SANITIZE vector<NodeData> nodeGetAll() {
        vector<NodeData> a = nodeSeg.getAll();
        vector<NodeData> res(hi + 1);
        for (int v = lo; v <= hi; v++) res[v] = a[pos[v]];
        return res;
    }

    // O(log^2 n) -- the data of the nodes on the path a..b, read a -> b
    LEETCODE_NO_SANITIZE NodeData nodePathQuery(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodePathQuery");
        NodeData res = NodeData();  // (set before it is read: any says when)
        bool any = false;
        int downs[64], m = 0;  // the chain pieces on b's side, bottom first (walked last, top first)
        while (head[a] != head[b]) {
            if (dep[head[a]] >= dep[head[b]]) {
                int l = pos[head[a]], r = pos[a];
                NodeData piece = nodeReverse(nodeSeg.query(l, r));
                res = any ? nodeCombine(res, piece) : piece, any = true;
                a = par[head[a]];
            } else {
                downs[m++] = b;
                b = par[head[b]];
            }
        }
        if (pos[a] >= pos[b]) {  // the piece holding the lca: b is the top
            int l = pos[b], r = pos[a];
            NodeData piece = nodeReverse(nodeSeg.query(l, r));
            res = any ? nodeCombine(res, piece) : piece, any = true;
        } else {
            int l = pos[a], r = pos[b];
            NodeData piece = nodeSeg.query(l, r);
            res = any ? nodeCombine(res, piece) : piece, any = true;
        }
        while (m > 0) {
            int d = downs[--m], l = pos[head[d]], r = pos[d];
            NodeData piece = nodeSeg.query(l, r);
            res = any ? nodeCombine(res, piece) : piece, any = true;
        }
        return res;
    }

    // O(log^2 n) -- tag applied to every one of the nodes on the path a..b
    LEETCODE_NO_SANITIZE void nodePathUpdate(int a, int b, const NodeTag& tag) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodePathUpdate");
        while (head[a] != head[b]) {
            if (dep[head[a]] < dep[head[b]]) swap(a, b);
            nodeSeg.update(pos[head[a]], pos[a], tag);
            a = par[head[a]];
        }
        int l = pos[a], r = pos[b];
        if (l > r) swap(l, r);
        nodeSeg.update(l, r, tag);
    }

    // O(log n) -- the data of the nodes in node's subtree (read in position order: a node, then its heavy child's
    // subtree, then the others'; only an answer that does not depend on the order means anything here)
    LEETCODE_NO_SANITIZE NodeData nodeSubtreeQuery(int node) {
        if (node < lo || node > hi) bad("nodeSubtreeQuery");
        return nodeSeg.query(pos[node], pos[node] + sz[node] - 1);
    }

    // O(log n) -- tag applied to every node in node's subtree
    LEETCODE_NO_SANITIZE void nodeSubtreeUpdate(int node, const NodeTag& tag) {
        if (node < lo || node > hi) bad("nodeSubtreeUpdate");
        nodeSeg.update(pos[node], pos[node] + sz[node] - 1, tag);
    }

    // ---- walks: nodeFirstFailOnPath / nodeFirstFailUp (the site's walks checkbox) ----
    // O(log^2 n) -- returns v, the first failing node walking from a to b (a itself first): the first v where
    // nodeOk(nodePathQuery(a, v), x) is false (nodeOk: the condition you fill in at the top). -1 when no node fails
    LEETCODE_NO_SANITIZE int nodeFirstFailOnPath(int a, int b, const NodeOkArg& x) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodeFirstFailOnPath");
        NodeData acc = NodeData();  // everything passed so far, joined in walking order (any: there is some)
        bool any = false;
        int downs[64], m = 0;  // the chain pieces on b's side, bottom first (walked last, top first)
        while (head[a] != head[b]) {
            if (dep[head[a]] >= dep[head[b]]) {
                int l = pos[head[a]], r = pos[a];
                int i = nodeSeg.walk(l, r, acc, any, x, true);
                if (i >= 0) return order[i];
                a = par[head[a]];
            } else {
                downs[m++] = b;
                b = par[head[b]];
            }
        }
        if (pos[a] >= pos[b]) {  // the piece holding the lca: b is the top
            int l = pos[b], r = pos[a];
            int i = nodeSeg.walk(l, r, acc, any, x, true);
            if (i >= 0) return order[i];
        } else {
            int l = pos[a], r = pos[b];
            int i = nodeSeg.walk(l, r, acc, any, x, false);
            if (i >= 0) return order[i];
        }
        while (m > 0) {
            int d = downs[--m], l = pos[head[d]], r = pos[d];
            int i = nodeSeg.walk(l, r, acc, any, x, false);
            if (i >= 0) return order[i];
        }
        return -1;
    }

    // O(log^2 n) -- returns v, the first failing node going up from node (node itself first; the same as
    // nodeFirstFailOnPath(node, root, x)). -1 when no node up to the root fails. The highest node you can reach is the
    // one just below v (none when v is node itself), or the root when -1
    LEETCODE_NO_SANITIZE int nodeFirstFailUp(int node, const NodeOkArg& x) {
        if (node < lo || node > hi) bad("nodeFirstFailUp");
        return nodeFirstFailOnPath(node, root, x);
    }
    // ---- end of walks ----

    // the lower end of the edge a - b, the node its weight is kept under (a and b in either order)
    LEETCODE_NO_SANITIZE int edgeAt(const char* name, int a, int b) const {
        if (a < lo || a > hi || b < lo || b > hi) bad(name);
        if (par[a] == b) return a;
        if (par[b] == a) return b;
        throw out_of_range(string(name) + ": needs an edge between a and b");
    }

    // O(log n) -- the data of the edge a - b alone; a and b are the edge's two ends, in either order
    LEETCODE_NO_SANITIZE EdgeData edgeGet(int a, int b) {
        int v = edgeAt("edgeGet", a, b);
        return edgeSeg.get(pos[v] - 1);
    }

    // O(log n) -- the weight of the edge a - b becomes w; a and b are the edge's two ends, in either order
    LEETCODE_NO_SANITIZE void edgeAssign(int a, int b, const EdgeVal& w) {
        int v = edgeAt("edgeAssign", a, b);
        edgeSeg.set(pos[v] - 1, edgeLeaf(w, par[v], v));
    }

    // O(log n) -- tag applied to the edge a - b; a and b are the edge's two ends, in either order
    LEETCODE_NO_SANITIZE void edgeUpdate(int a, int b, const EdgeTag& tag) {
        int v = edgeAt("edgeUpdate", a, b);
        int p = pos[v] - 1;
        edgeSeg.update(p, p, tag);
    }

    // O(n) -- every edge as (parent, child, data), sorted by child
    LEETCODE_NO_SANITIZE vector<tuple<int, int, EdgeData>> edgeGetAll() {
        vector<EdgeData> a = edgeSeg.getAll();
        vector<tuple<int, int, EdgeData>> res;
        res.reserve(hi - lo);
        for (int v = lo; v <= hi; v++)
            if (par[v] >= 0) res.emplace_back(par[v], v, a[pos[v] - 1]);
        return res;
    }

    // O(log^2 n) -- the data of the edges on the path a..b, read a -> b; throws out_of_range when a == b (no edges)
    LEETCODE_NO_SANITIZE EdgeData edgePathQuery(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgePathQuery");
        EdgeData res = EdgeData();  // (set before it is read: any says when)
        bool any = false;
        int downs[64], m = 0;  // the chain pieces on b's side, bottom first (walked last, top first)
        while (head[a] != head[b]) {
            if (dep[head[a]] >= dep[head[b]]) {
                int l = pos[head[a]], r = pos[a];
                EdgeData piece = edgeReverse(edgeSeg.query(l - 1, r - 1));
                res = any ? edgeCombine(res, piece) : piece, any = true;
                a = par[head[a]];
            } else {
                downs[m++] = b;
                b = par[head[b]];
            }
        }
        if (pos[a] > pos[b]) {  // the piece holding the lca (b): its edges sit after the lca's position
            int l = pos[b] + 1, r = pos[a];
            EdgeData piece = edgeReverse(edgeSeg.query(l - 1, r - 1));
            res = any ? edgeCombine(res, piece) : piece, any = true;
        } else if (pos[a] < pos[b]) {
            int l = pos[a] + 1, r = pos[b];
            EdgeData piece = edgeSeg.query(l - 1, r - 1);
            res = any ? edgeCombine(res, piece) : piece, any = true;
        }
        while (m > 0) {
            int d = downs[--m], l = pos[head[d]], r = pos[d];
            EdgeData piece = edgeSeg.query(l - 1, r - 1);
            res = any ? edgeCombine(res, piece) : piece, any = true;
        }
        if (!any)
            throw out_of_range("edgePathQuery: needs a != b (a path from a node to itself has no edges)");
        return res;
    }

    // O(log^2 n) -- tag applied to every one of the edges on the path a..b (nothing when a == b)
    LEETCODE_NO_SANITIZE void edgePathUpdate(int a, int b, const EdgeTag& tag) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgePathUpdate");
        while (head[a] != head[b]) {
            if (dep[head[a]] < dep[head[b]]) swap(a, b);
            edgeSeg.update(pos[head[a]] - 1, pos[a] - 1, tag);
            a = par[head[a]];
        }
        int l = pos[a], r = pos[b];
        if (l > r) swap(l, r);
        if (l < r) edgeSeg.update(l, r - 1, tag);  // (the lca's own position is the edge above it)
    }

    // O(log n) -- the data of the edges below node (read in position order: a node, then its heavy child's subtree,
    // then the others'; only an answer that does not depend on the order means anything here); throws out_of_range when
    // node is a leaf (no edges)
    LEETCODE_NO_SANITIZE EdgeData edgeSubtreeQuery(int node) {
        if (node < lo || node > hi) bad("edgeSubtreeQuery");
        if (sz[node] == 1) throw out_of_range("edgeSubtreeQuery: node is a leaf, so there are no edges below it");
        return edgeSeg.query(pos[node], pos[node] + sz[node] - 2);
    }

    // O(log n) -- tag applied to every edge below node (nothing when node is a leaf)
    LEETCODE_NO_SANITIZE void edgeSubtreeUpdate(int node, const EdgeTag& tag) {
        if (node < lo || node > hi) bad("edgeSubtreeUpdate");
        if (sz[node] > 1) edgeSeg.update(pos[node], pos[node] + sz[node] - 2, tag);
    }

    // ---- walks: edgeFirstFailOnPath / edgeFirstFailUp (the site's walks checkbox) ----
    // O(log^2 n) -- returns (node1, node2), the first failing edge as its two end nodes: node1 is the end nearer a,
    // node2 the end nearer b. Walking from a to b, edges are joined on one at a time; the first edge that makes
    // edgeOk(the edges joined so far, x) false is the answer (edgeOk: the condition you fill in at the top). (-1, -1)
    // when no edge fails (and when a == b: no edges)
    LEETCODE_NO_SANITIZE pair<int, int> edgeFirstFailOnPath(int a, int b, const EdgeOkArg& x) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgeFirstFailOnPath");
        EdgeData acc = EdgeData();  // everything passed so far, joined in walking order (any: there is some)
        bool any = false;
        int downs[64], m = 0;  // the chain pieces on b's side, bottom first (walked last, top first)
        while (head[a] != head[b]) {
            if (dep[head[a]] >= dep[head[b]]) {
                int l = pos[head[a]], r = pos[a];
                int i = edgeSeg.walk(l - 1, r - 1, acc, any, x, true);
                if (i >= 0) return {order[i + 1], par[order[i + 1]]};  // (item p - 1: the edge above position p)
                a = par[head[a]];
            } else {
                downs[m++] = b;
                b = par[head[b]];
            }
        }
        if (pos[a] > pos[b]) {  // the piece holding the lca (b): its edges sit after the lca's position
            int l = pos[b] + 1, r = pos[a];
            int i = edgeSeg.walk(l - 1, r - 1, acc, any, x, true);
            if (i >= 0) return {order[i + 1], par[order[i + 1]]};  // (item p - 1: the edge above position p)
        } else if (pos[a] < pos[b]) {
            int l = pos[a] + 1, r = pos[b];
            int i = edgeSeg.walk(l - 1, r - 1, acc, any, x, false);
            if (i >= 0) return {par[order[i + 1]], order[i + 1]};  // (item p - 1: the edge above position p)
        }
        while (m > 0) {
            int d = downs[--m], l = pos[head[d]], r = pos[d];
            int i = edgeSeg.walk(l - 1, r - 1, acc, any, x, false);
            if (i >= 0) return {par[order[i + 1]], order[i + 1]};  // (item p - 1: the edge above position p)
        }
        return {-1, -1};
    }

    // O(log^2 n) -- returns (node1, node2), the first failing edge going up from node: node1 is its lower end, node2
    // its upper end (node1's parent). The same as edgeFirstFailOnPath(node, root, x). (-1, -1) when no edge up to the
    // root fails. The highest node you can reach is node1 (node itself when the edge above node fails), or the root
    // when (-1, -1)
    LEETCODE_NO_SANITIZE pair<int, int> edgeFirstFailUp(int node, const EdgeOkArg& x) {
        if (node < lo || node > hi) bad("edgeFirstFailUp");
        return edgeFirstFailOnPath(node, root, x);
    }
    // ---- end of walks ----

    [[noreturn]] void bad(const char* name) const {
        throw out_of_range(string(name) + ": needs " + to_string(lo) + " <= node <= " + to_string(hi));
    }

    LEETCODE_NO_SANITIZE int lcaOf(int a, int b) const {
        while (head[a] != head[b]) {
            if (dep[head[a]] > dep[head[b]]) a = par[head[a]];
            else b = par[head[b]];
        }
        return dep[a] < dep[b] ? a : b;
    }

    // the node k steps above node (k <= its depth): a whole chain at a time
    LEETCODE_NO_SANITIZE int kthOf(int node, int k) const {
        while (true) {
            int h = head[node], d = pos[node] - pos[h];
            if (k <= d) return order[pos[node] - k];
            k -= d + 1;
            node = par[h];
        }
    }

    LEETCODE_NO_SANITIZE int distOf(int a, int b) const { return dep[a] + dep[b] - 2 * dep[lcaOf(a, b)]; }

    // of the three pairwise lcas two are equal and the third, the deeper one, is the median
    LEETCODE_NO_SANITIZE int medianOf(int a, int b, int c) const {
        int x = lcaOf(a, b), y = lcaOf(a, c), z = lcaOf(b, c);
        if (dep[y] > dep[x]) x = y;
        return dep[z] > dep[x] ? z : x;
    }

    LEETCODE_NO_SANITIZE bool above(int a, int b) const { return pos[a] <= pos[b] && pos[b] < pos[a] + sz[a]; }

    LEETCODE_NO_SANITIZE bool onPath(int a, int b, int node) const {
        return above(lcaOf(a, b), node) && (above(node, a) || above(node, b));
    }

    // the neighbor of a on the way to b (a != b): the child holding b when b is below a, else a's parent
    LEETCODE_NO_SANITIZE int nextOf(int a, int b) const {
        return above(a, b) ? kthOf(b, dep[b] - dep[a] - 1) : par[a];
    }

    LEETCODE_NO_SANITIZE int lowerPos(int s, int e, int x) const {  // first index in [s, e) with depthPos >= x
        while (s < e) {
            int m = (s + e) >> 1;
            if (depthPos[m] < x) s = m + 1;
            else e = m;
        }
        return s;
    }

    // O(log n) -- lowest common ancestor of a and b
    LEETCODE_NO_SANITIZE int lca(int a, int b) const {
        if (a < lo || a > hi || b < lo || b > hi) bad("lca");
        return lcaOf(a, b);
    }

    // O(log n) -- number of edges on the path a..b
    LEETCODE_NO_SANITIZE int unweightedDist(int a, int b) const {
        if (a < lo || a > hi || b < lo || b > hi) bad("unweightedDist");
        return distOf(a, b);
    }

    // O(1) -- edges from the root to node (the root is depth 0)
    LEETCODE_NO_SANITIZE int depth(int node) const {
        if (node < lo || node > hi) bad("depth");
        return dep[node];
    }

    // O(1) -- node's parent (-1 for the root)
    LEETCODE_NO_SANITIZE int parent(int node) const {
        if (node < lo || node > hi) bad("parent");
        return par[node];
    }

    // O(log n) -- the node k steps above node (k = 0 is node itself; -1 if that is past the root); needs k >= 0
    LEETCODE_NO_SANITIZE int kthAncestor(int node, int k) const {
        if (node < lo || node > hi) bad("kthAncestor");
        if (k < 0) throw out_of_range("kthAncestor: needs k >= 0");
        return k <= dep[node] ? kthOf(node, k) : -1;
    }

    // O(1) -- is a an ancestor of b? (true when a == b)
    LEETCODE_NO_SANITIZE bool isAncestor(int a, int b) const {
        if (a < lo || a > hi || b < lo || b > hi) bad("isAncestor");
        return above(a, b);
    }

    // O(1) -- number of nodes in node's subtree (node included)
    LEETCODE_NO_SANITIZE int subtreeSize(int node) const {
        if (node < lo || node > hi) bad("subtreeSize");
        return sz[node];
    }

    // O(log n) -- number of nodes in node's subtree at depth d (the root is depth 0); 0 when there are none
    LEETCODE_NO_SANITIZE int countAtDepthInSubtree(int node, int d) const {
        if (node < lo || node > hi) bad("countAtDepthInSubtree");
        if (d < 0 || d + 1 >= (int)depthStart.size()) return 0;
        int s = depthStart[d], e = depthStart[d + 1], l = pos[node];
        return lowerPos(s, e, l + sz[node]) - lowerPos(s, e, l);
    }

    // O(log n) -- lca of a and b if the tree were rooted at r instead
    LEETCODE_NO_SANITIZE int lcaRootedAt(int r, int a, int b) const {
        if (r < lo || r > hi || a < lo || a > hi || b < lo || b > hi) bad("lcaRootedAt");
        return medianOf(a, b, r);
    }

    // O(log n) -- node's parent if the tree were rooted at r (-1 when node == r)
    LEETCODE_NO_SANITIZE int parentRootedAt(int r, int node) const {
        if (r < lo || r > hi || node < lo || node > hi) bad("parentRootedAt");
        return node == r ? -1 : nextOf(node, r);
    }

    // O(log n) -- size of node's subtree if the tree were rooted at r
    LEETCODE_NO_SANITIZE int subtreeSizeRootedAt(int r, int node) const {
        if (r < lo || r > hi || node < lo || node > hi) bad("subtreeSizeRootedAt");
        if (node == r) return n;
        // r hangs below node: everything but the child holding r
        if (above(node, r)) return n - sz[kthOf(r, dep[r] - dep[node] - 1)];
        return sz[node];
    }

    // O(log n) -- the kth node walking a -> b (k = 0 is a, k = unweightedDist(a, b) is b; -1 if k is past b); needs
    // k >= 0
    LEETCODE_NO_SANITIZE int kthNodeOnPath(int a, int b, int k) const {
        if (a < lo || a > hi || b < lo || b > hi) bad("kthNodeOnPath");
        if (k < 0) throw out_of_range("kthNodeOnPath: needs k >= 0");
        int c = lcaOf(a, b), up = dep[a] - dep[c], total = up + dep[b] - dep[c];
        if (k > total) return -1;
        return k <= up ? kthOf(a, k) : kthOf(b, total - k);
    }

    // O(log n) -- the neighbor of a one step toward b (-1 if a == b)
    LEETCODE_NO_SANITIZE int nextNodeOnPath(int a, int b) const {
        if (a < lo || a > hi || b < lo || b > hi) bad("nextNodeOnPath");
        return a == b ? -1 : nextOf(a, b);
    }

    // O(log n) -- does the path a..b pass through node? (a and b count)
    LEETCODE_NO_SANITIZE bool isOnPath(int a, int b, int node) const {
        if (a < lo || a > hi || b < lo || b > hi || node < lo || node > hi) bad("isOnPath");
        return onPath(a, b, node);
    }

    // O(log n) -- fewest edges from node to any node on the path a..b (0 if node is on it)
    LEETCODE_NO_SANITIZE int unweightedDistToPath(int a, int b, int node) const {
        if (a < lo || a > hi || b < lo || b > hi || node < lo || node > hi) bad("unweightedDistToPath");
        return distOf(node, medianOf(a, b, node));
    }

    // O(log n) -- fewest edges between any node on path a..b and any node on path c..d (0 if they share a node)
    LEETCODE_NO_SANITIZE int unweightedDistBetweenPaths(int a, int b, int c, int d) const {
        if (a < lo || a > hi || b < lo || b > hi || c < lo || c > hi || d < lo || d > hi)
            bad("unweightedDistBetweenPaths");
        int p = medianOf(a, b, c);  // where c's side meets the path a..b
        if (p != medianOf(a, b, d)) return 0;  // c and d meet it at different nodes, so c..d runs along it
        return distOf(p, medianOf(c, d, p));
    }

    // O(log n) -- the one node that lies on all three paths between a, b and c
    LEETCODE_NO_SANITIZE int median(int a, int b, int c) const {
        if (a < lo || a > hi || b < lo || b > hi || c < lo || c > hi) bad("median");
        return medianOf(a, b, c);
    }

    // O(log n) -- the shared part of paths a..b and c..d as its two end nodes {p, q}, p first walking a -> b; p == q
    // if they share one node; {-1, -1} if they share none
    LEETCODE_NO_SANITIZE pair<int, int> pathIntersection(int a, int b, int c, int d) const {
        if (a < lo || a > hi || b < lo || b > hi || c < lo || c > hi || d < lo || d > hi) bad("pathIntersection");
        int p = medianOf(a, b, c), q = medianOf(a, b, d);  // where c's side and d's side meet the path a..b
        if (p == q) return onPath(c, d, p) ? pair<int, int>{p, p} : pair<int, int>{-1, -1};
        return distOf(a, p) < distOf(a, q) ? pair<int, int>{p, q} : pair<int, int>{q, p};
    }

    // O(K + log n) -- every node on the path a..b, in order from a (K = how many)
    LEETCODE_NO_SANITIZE vector<int> pathNodes(int a, int b) const {
        if (a < lo || a > hi || b < lo || b > hi) bad("pathNodes");
        int c = lcaOf(a, b), up = dep[a] - dep[c], len = up + dep[b] - dep[c] + 1;
        vector<int> out(len);
        int* p = out.data();
        for (int i = 0; a != c; a = par[a]) p[i++] = a;
        p[up] = c;
        for (int i = len - 1; b != c; b = par[b]) p[i--] = b;
        return out;
    }
};
