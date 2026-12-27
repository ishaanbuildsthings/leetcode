// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/generic-seg-trees/GenericLazyTreap.complex.fast.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// FAST MODE drawbacks compared with GenericLazyTreap.complex.cpp:
//   - sanitizers are skipped in this template and in what you fill in, so a bad access in it goes unreported
// Same public operations and answers, same limits; it needs GCC or Clang and C++17.

// LEETCODE_NO_SANITIZE skips sanitizers in a function. It only changes anything where sanitizers run, like LeetCode: on
// Codeforces it compiles and does nothing.
// This template already uses it. To go further, put it on the one function with your hot loop:
//   LEETCODE_NO_SANITIZE long long maxSum(vector<int>& nums, int k) {
// A lambda needs its own: [&](int x) LEETCODE_NO_SANITIZE { ... }. It does not carry into anything that function calls.
// Bad memory accesses in a marked function go unreported.
#ifndef LEETCODE_NO_SANITIZE
#define LEETCODE_NO_SANITIZE __attribute__((no_sanitize("address"), no_sanitize("undefined")))
#endif
#define LEETCODE_NO_SANITIZE_INLINE LEETCODE_NO_SANITIZE __attribute__((always_inline)) inline

// Any helper these functions call needs LEETCODE_NO_SANITIZE too, and so does a Node or Tag constructor.

// e.g. long long, char, pair, struct, ...
using RawVal = char;

struct Node {
    // int cnt[26];  // how many of each letter
    // char first, last;  // the letters at the two ends
    // int len;
    // LEETCODE_NO_SANITIZE Node() {  // can make an empty constructor which runs every time a Node is made
    //     for (int c = 0; c < 26; c++) cnt[c] = 0;  // (the other fields are always set before they're read)
    // }
};

// We never need to worry about initializing empty tags or anything, these tags come in via rangeUpdate(l, r, tag) calls
// or when pushed down from parents
struct Tag {
    // bool assign;  // every element becomes letter, if set
    // char letter;
    // int shift;  // then every letter moves this many places on, z wrapping to a (0..25; 0 = none)
};

LEETCODE_NO_SANITIZE Node leaf(const RawVal& v) {
    // Node res;
    // res.cnt[v - 'a'] = 1;
    // res.first = res.last = v;
    // res.len = 1;
    // return res;
}

LEETCODE_NO_SANITIZE Node combine(const Node& left, const Node& right) {
    // Node res;
    // for (int c = 0; c < 26; c++) res.cnt[c] = left.cnt[c] + right.cnt[c];
    // res.first = left.first, res.last = right.last;
    // res.len = left.len + right.len;
    // return res;
}

// node becomes the Node of its segment read backwards
LEETCODE_NO_SANITIZE Node reverse(Node node) {
    // This is NOT mutating since node is taken by value in the arg, we can also just make a new node if needed
    // swap(node.first, node.last);  // (read backwards, the two ends trade places)
    // return node;
}

// return a new node: this node after tag is applied to it
// this function is never called with a tag that never existed, but tags can have things like pending false values or
// pending no-ops (for instance two lazy bools canceling) and we still need to check for this and no-op (could just
// return original node)
LEETCODE_NO_SANITIZE Node apply(Node node, const Tag& tag) {
    // This is NOT mutating since node is taken by value in the arg, we can also just make a new node if needed
    // if (tag.assign) {
    //     for (int c = 0; c < 26; c++) node.cnt[c] = 0;
    //     node.cnt[tag.letter - 'a'] = node.len;
    //     node.first = node.last = tag.letter;
    // }
    // if (tag.shift) {
    //     rotate(node.cnt, node.cnt + 26 - tag.shift, node.cnt + 26);  // (letter c's count moves to c + shift)
    //     node.first = 'a' + (node.first - 'a' + tag.shift) % 26;
    //     node.last = 'a' + (node.last - 'a' + tag.shift) % 26;
    // }
    // return node;
}

// a tag that is the old tag, then the new tag
LEETCODE_NO_SANITIZE Tag compose(Tag old, const Tag& newer) {
    // This is NOT mutating since old is taken by value in the arg, we can also just make a new tag if needed
    // if (newer.assign) return newer;  // (a later assign wipes out everything before it)
    // old.shift = (old.shift + newer.shift) % 26;  // (shifts add up, still after old's assign if it had one)
    // return old;
}

// ---- walks: ok, the condition firstFailRight / firstFailLeft test (the site's walks checkbox) ----
// What you pass to firstFailRight / firstFailLeft as x (e.g. long long, pair, struct, ...).
using OkArg = pair<char, int>;  // (the letter, k)

// The condition the walks test. node: the combined Node of the range a walk has grown so far (a[l..i] for
// firstFailRight, a[i..r] for firstFailLeft), the same Node rangeQuery returns. x: what you passed to the walk (a
// bound, a k, a budget, ...). As the range grows, ok must hold for a while and then fail for good.
// node.cnt[c] counts letter c over the whole range from l, so it already is the seen counter a walk written by
// hand keeps (seen += cnt for each whole node it skips): nothing to carry.
bool ok(const Node& node, const OkArg& x) {
    // return node.cnt[x.first - 'a'] < x.second;  // (fewer than k so far: the walks stop at the k-th)
}
// ---- end of walks ----

// A vector whose [] and size() always inline, even with sanitizers skipped (libstdc++ only; elsewhere a plain vector)
template <typename U>
struct HotVector : vector<U> {
    using vector<U>::vector;
    HotVector() = default;
    HotVector(const vector<U>& other) : vector<U>(other) {}
    HotVector(vector<U>&& other) : vector<U>(move(other)) {}
#ifdef __GLIBCXX__
    LEETCODE_NO_SANITIZE_INLINE typename vector<U>::reference operator[](size_t i) { return this->_M_impl._M_start[i]; }
    LEETCODE_NO_SANITIZE_INLINE typename vector<U>::const_reference operator[](size_t i) const { return this->_M_impl._M_start[i]; }
    LEETCODE_NO_SANITIZE_INLINE size_t size() const { return size_t(this->_M_impl._M_finish - this->_M_impl._M_start); }
#endif
};


struct LazyTreap {
    struct Item {
        Node self, agg; // a[i] alone, and its subtree
        int L = 0, R = 0, sz = 0;
        unsigned long long pr = 0;
        bool rev = false, tagged = false;
        Tag lz; // pending for the children when tagged
    };
    // one pool shared by every LazyTreap, so cut / paste move nodes between them (item 0 = the empty tree)
    static inline HotVector<Item> nd;
    int root = 0;

    LEETCODE_NO_SANITIZE static unsigned long long rnd() {
        static mt19937_64 g(chrono::steady_clock::now().time_since_epoch().count());
        return g();
    }

    LEETCODE_NO_SANITIZE static int newItem(const RawVal& v) {
        Item it;
        it.self = it.agg = leaf(v);
        it.sz = 1, it.pr = rnd();
        nd.push_back(it);
        return nd.size() - 1;
    }

    LEETCODE_NO_SANITIZE static void pull(int t) {
        Item& x = nd[t];
        x.sz = 1 + nd[x.L].sz + nd[x.R].sz;
        x.agg = x.self;
        if (x.L) x.agg = combine(nd[x.L].agg, x.agg);
        if (x.R) x.agg = combine(x.agg, nd[x.R].agg);
    }

    LEETCODE_NO_SANITIZE static void flip(int t) {
        if (!t) return;
        swap(nd[t].L, nd[t].R);
        nd[t].agg = reverse(nd[t].agg);
        nd[t].rev ^= 1;
    }

    LEETCODE_NO_SANITIZE static void applyTag(int t, const Tag& g) {
        if (!t) return;
        nd[t].self = apply(nd[t].self, g);
        nd[t].agg = apply(nd[t].agg, g);
        if (nd[t].tagged) nd[t].lz = compose(nd[t].lz, g);
        else nd[t].lz = g, nd[t].tagged = true;
    }

    LEETCODE_NO_SANITIZE static void push(int t) {
        if (nd[t].rev) flip(nd[t].L), flip(nd[t].R), nd[t].rev = false;
        if (nd[t].tagged) applyTag(nd[t].L, nd[t].lz), applyTag(nd[t].R, nd[t].lz), nd[t].tagged = false;
    }

    // a = the first k items of t, b = the rest
    LEETCODE_NO_SANITIZE static void splitAt(int t, int k, int& a, int& b) {
        if (!t) return void(a = b = 0);
        push(t);
        if (nd[nd[t].L].sz < k) splitAt(nd[t].R, k - nd[nd[t].L].sz - 1, nd[t].R, b), a = t;
        else splitAt(nd[t].L, k, a, nd[t].L), b = t;
        pull(t);
    }

    LEETCODE_NO_SANITIZE static int join(int a, int b) {
        if (!a || !b) return a ? a : b;
        if (nd[a].pr > nd[b].pr) {
            push(a);
            nd[a].R = join(nd[a].R, b);
            pull(a);
            return a;
        }
        push(b);
        nd[b].L = join(a, nd[b].L);
        pull(b);
        return b;
    }

    // the Node of items l..r of t: walks down and combines the pieces that cover them (no split / merge)
    LEETCODE_NO_SANITIZE static Node rq(int t, int l, int r) {
        if (l <= 0 && r >= nd[t].sz - 1) return nd[t].agg;
        push(t);
        int ls = nd[nd[t].L].sz;
        if (r < ls) return rq(nd[t].L, l, r);
        if (l > ls) return rq(nd[t].R, l - ls - 1, r - ls - 1);
        Node res = nd[t].self;
        if (l < ls) res = combine(rq(nd[t].L, l, ls - 1), res);
        if (r > ls) res = combine(res, rq(nd[t].R, 0, r - ls - 1));
        return res;
    }

    // a[i] = val in t's subtree, recomputing the nodes on the way back up
    LEETCODE_NO_SANITIZE static void setAt(int t, int i, const RawVal& val) {
        push(t);
        int ls = nd[nd[t].L].sz;
        if (i < ls) setAt(nd[t].L, i, val);
        else if (i > ls) setAt(nd[t].R, i - ls - 1, val);
        else nd[t].self = leaf(val);
        pull(t);
    }

    // tag applied to items l..r of t: tags the subtrees that cover them (no split / merge)
    LEETCODE_NO_SANITIZE static void updateRange(int t, int l, int r, const Tag& tag) {
        if (!t || r < 0 || l >= nd[t].sz) return;
        if (l <= 0 && r >= nd[t].sz - 1) return applyTag(t, tag);
        push(t);
        int ls = nd[nd[t].L].sz;
        updateRange(nd[t].L, l, r, tag);
        if (l <= ls && ls <= r) nd[t].self = apply(nd[t].self, tag);
        updateRange(nd[t].R, l - ls - 1, r - ls - 1, tag);
        pull(t);
    }

    // O(n)
    LEETCODE_NO_SANITIZE LazyTreap(const vector<RawVal>& a = {}) {
        if (nd.empty()) nd.emplace_back();
        vector<int> st, order;
        for (const RawVal& v : a) {
            int x = newItem(v), last = 0;
            while (!st.empty() && nd[st.back()].pr < nd[x].pr) last = st.back(), st.pop_back();
            nd[x].L = last;
            if (!st.empty()) nd[st.back()].R = x;
            st.push_back(x);
        }
        root = st.empty() ? 0 : st[0];
        // pull children before parents: the reverse of a preorder
        if (root) order.push_back(root);
        for (size_t i = 0; i < order.size(); i++) {
            if (nd[order[i]].L) order.push_back(nd[order[i]].L);
            if (nd[order[i]].R) order.push_back(nd[order[i]].R);
        }
        for (int i = order.size() - 1; i >= 0; i--) pull(order[i]);
    }

    LEETCODE_NO_SANITIZE static LazyTreap wrap(int t) {
        LazyTreap res;
        res.root = t;
        return res;
    }

    // how many elements
    LEETCODE_NO_SANITIZE int size() { return nd[root].sz; }

    // the Node of a[i]; needs 0 <= i < size(), else out_of_range
    LEETCODE_NO_SANITIZE Node pointGet(int i) {
        if (i < 0 || i >= size()) throw out_of_range("pointGet: needs 0 <= i < size()");
        int t = root;
        while (true) {
            push(t);
            int ls = nd[nd[t].L].sz;
            if (i < ls) t = nd[t].L;
            else if (i == ls) return nd[t].self;
            else i -= ls + 1, t = nd[t].R;
        }
    }

    // a[i] = val; needs 0 <= i < size(), else out_of_range
    LEETCODE_NO_SANITIZE void pointAssign(int i, const RawVal& val) {
        if (i < 0 || i >= size()) throw out_of_range("pointAssign: needs 0 <= i < size()");
        setAt(root, i, val);
    }

    // insert val so it becomes a[i] (i = size() appends); needs 0 <= i <= size(), else out_of_range
    LEETCODE_NO_SANITIZE void insertAt(int i, const RawVal& val) {
        if (i < 0 || i > size()) throw out_of_range("insertAt: needs 0 <= i <= size()");
        int a, b;
        splitAt(root, i, a, b);
        root = join(join(a, newItem(val)), b);
    }

    LEETCODE_NO_SANITIZE void append(const RawVal& val) { root = join(root, newItem(val)); }

    // remove a[i]; needs 0 <= i < size(), else out_of_range
    LEETCODE_NO_SANITIZE void eraseAt(int i) {
        if (i < 0 || i >= size()) throw out_of_range("eraseAt: needs 0 <= i < size()");
        int a, b, c;
        splitAt(root, i, a, b);
        splitAt(b, 1, b, c);
        root = join(a, c);
    }

    // the Node of a[l..r]; needs 0 <= l <= r < size(), else out_of_range
    LEETCODE_NO_SANITIZE Node rangeQuery(int l, int r) {
        if (l < 0 || r >= size() || l > r) throw out_of_range("rangeQuery: needs 0 <= l <= r < size()");
        return rq(root, l, r);
    }

    // the Node of the whole array; needs size() >= 1, else out_of_range
    LEETCODE_NO_SANITIZE Node rangeQueryAll() {
        if (!root) throw out_of_range("rangeQueryAll: needs size() >= 1");
        return nd[root].agg;
    }

    // every element's Node, left to right: {pointGet(0), ..., pointGet(size() - 1)}; O(N), where size() pointGets
    // cost N log N
    LEETCODE_NO_SANITIZE vector<Node> getAll() {
        vector<Node> res;
        res.reserve(size());
        vector<int> st;
        int t = root;
        while (t || !st.empty()) {
            while (t) {
                push(t);
                st.push_back(t);
                t = nd[t].L;
            }
            t = st.back(), st.pop_back();
            res.push_back(nd[t].self);
            t = nd[t].R;
        }
        return res;
    }

    // tag applied to every element of a[l..r]; needs 0 <= l <= r < size(), else out_of_range
    LEETCODE_NO_SANITIZE void rangeUpdate(int l, int r, const Tag& tag) {
        if (l < 0 || r >= size() || l > r) throw out_of_range("rangeUpdate: needs 0 <= l <= r < size()");
        updateRange(root, l, r, tag);
    }

    // reverse a[l..r]; needs 0 <= l <= r < size(), else out_of_range
    LEETCODE_NO_SANITIZE void rangeReverse(int l, int r) {
        if (l < 0 || r >= size() || l > r) throw out_of_range("rangeReverse: needs 0 <= l <= r < size()");
        int a, b, c;
        splitAt(root, l, a, b);
        splitAt(b, r - l + 1, b, c);
        flip(b);
        root = join(join(a, b), c);
    }

    // remove a[l..r] and get it back as a LazyTreap of its own; needs 0 <= l <= r < size(), else out_of_range
    LEETCODE_NO_SANITIZE LazyTreap cut(int l, int r) {
        if (l < 0 || r >= size() || l > r) throw out_of_range("cut: needs 0 <= l <= r < size()");
        int a, b, c;
        splitAt(root, l, a, b);
        splitAt(b, r - l + 1, b, c);
        root = join(a, c);
        return wrap(b);
    }

    // insert all of other so it starts at a[i] (other ends up empty); needs 0 <= i <= size(), else out_of_range
    LEETCODE_NO_SANITIZE void paste(int i, LazyTreap& other) {
        if (i < 0 || i > size()) throw out_of_range("paste: needs 0 <= i <= size()");
        int a, b;
        splitAt(root, i, a, b);
        root = join(join(a, other.root), b);
        other.root = 0;
    }
    LEETCODE_NO_SANITIZE void paste(int i, LazyTreap&& other) { paste(i, other); }

    // append all of other (other ends up empty)
    LEETCODE_NO_SANITIZE void merge(LazyTreap& other) {
        root = join(root, other.root);
        other.root = 0;
    }
    LEETCODE_NO_SANITIZE void merge(LazyTreap&& other) { merge(other); }

    // split into a[0..k-1] and a[k..] (this one ends up empty); needs 0 <= k <= size(), else out_of_range
    LEETCODE_NO_SANITIZE pair<LazyTreap, LazyTreap> split(int k) {
        if (k < 0 || k > size()) throw out_of_range("split: needs 0 <= k <= size()");
        int a, b;
        splitAt(root, k, a, b);
        root = 0;
        return {wrap(a), wrap(b)};
    }

    // split into a[0..l-1], a[l..r], a[r+1..] (this one ends up empty); needs 0 <= l <= r < size(), else out_of_range
    LEETCODE_NO_SANITIZE tuple<LazyTreap, LazyTreap, LazyTreap> trisect(int l, int r) {
        if (l < 0 || r >= size() || l > r) throw out_of_range("trisect: needs 0 <= l <= r < size()");
        int a, b, c;
        splitAt(root, l, a, b);
        splitAt(b, r - l + 1, b, c);
        root = 0;
        return {wrap(a), wrap(b), wrap(c)};
    }

    // cyclic shift a[l..r] left by k (a[l+k] moves to l; any k, taken mod r - l + 1); needs 0 <= l <= r < size(), else
    // out_of_range
    LEETCODE_NO_SANITIZE void rangeRotateLeft(int l, int r, long long k) {
        if (l < 0 || r >= size() || l > r) throw out_of_range("rangeRotateLeft: needs 0 <= l <= r < size()");
        int len = r - l + 1, a, b, c, b1, b2;
        k = ((k % len) + len) % len;
        splitAt(root, l, a, b);
        splitAt(b, len, b, c);
        splitAt(b, k, b1, b2);
        root = join(join(a, join(b2, b1)), c);
    }

    // cyclic shift a[l..r] right by k (a[r-k+1..r] move to the front; any k, taken mod r - l + 1); needs
    // 0 <= l <= r < size(), else out_of_range
    LEETCODE_NO_SANITIZE void rangeRotateRight(int l, int r, long long k) {
        if (l < 0 || r >= size() || l > r) throw out_of_range("rangeRotateRight: needs 0 <= l <= r < size()");
        rangeRotateLeft(l, r, -k);
    }

    // ---- walks: firstFailRight / firstFailLeft (the site's walks checkbox) ----
    // Walks: grow a range from one fixed end and find where ok (the function you fill in at the top) stops holding.
    // O(log N) expected calls to ok and combine.
    //
    // Both return an index, never a Node or a value:
    //   firstFailRight(l, x)  the first i >= l where ok(rangeQuery(l, i), x) is false, or size() if there's none
    //   firstFailLeft(r, x)   the last i <= r where ok(rangeQuery(i, r), x) is false, or -1 if there's none
    // You get l (or r) back when ok already fails on that one element. ok holds on everything before the answer (i - 1
    // or i + 1 is the last good end; that's l - 1 or r + 1, an empty range, when you got l or r back).
    //
    // There's no counter to keep. A walk written by hand for the k-th one from l keeps one: seen = 0, skip a whole node
    // while seen + (its count) < k, then seen += (its count). The node ok gets is everything from l combined, so its
    // count already is seen plus the next piece, and ok is just:
    //     return node.cnt < x;  (cnt: whatever field of your Node counts them, x: the k)
    //
    // With the example ok above:
    //   tr.firstFailRight(l, {'e', k})  the k-th 'e' at or after l (size() if none)
    //   tr.firstFailLeft(r, {'e', k})   the k-th 'e' at or before r, counting leftward (-1 if none)
    // Other oks for the example Node:
    //   for (int c = 0; c < 26; c++) if (!node.cnt[c]) return true; return false;  (a letter is still missing)
    //     tr.firstFailRight(l, x)  the first i >= l where a[l..i] holds every letter, x unused (size() if none)
    //
    // the first i >= l where ok(rangeQuery(l, i), x) is false, or size(); needs 0 <= l < size(), else out_of_range
    LEETCODE_NO_SANITIZE int firstFailRight(int l, const OkArg& x) {
        if (l < 0 || l >= size()) throw out_of_range("firstFailRight: needs 0 <= l < size()");
        Node acc;  // the Node of everything absorbed so far, a[l..] (got: there is some yet)
        bool got = false;
        return walkRight(root, l, x, acc, got);
    }

    // the last i <= r where ok(rangeQuery(i, r), x) is false, or -1; needs 0 <= r < size(), else out_of_range
    LEETCODE_NO_SANITIZE int firstFailLeft(int r, const OkArg& x) {
        if (r < 0 || r >= size()) throw out_of_range("firstFailLeft: needs 0 <= r < size()");
        Node acc;  // the Node of everything absorbed so far, a[..r] (got: there is some yet)
        bool got = false;
        return walkLeft(root, r, x, acc, got);
    }

    // the first fail among t's items from its item s on (s <= 0: all of them), counted inside t; t's size if none
    LEETCODE_NO_SANITIZE static int walkRight(int t, int s, const OkArg& x, Node& acc, bool& got) {
        int sz = nd[t].sz;
        if (!t || s >= sz) return sz;  // empty, or all of it before l
        if (s <= 0) {  // all of it in range: absorb it whole if ok still holds
            Node cand = got ? combine(acc, nd[t].agg) : nd[t].agg;
            if (ok(cand, x)) {
                acc = cand, got = true;
                return sz;
            }
        }
        push(t);
        int A = nd[t].L, B = nd[t].R, ls = nd[A].sz;
        if (s < ls) {  // the left subtree first
            int i = walkRight(A, s, x, acc, got);
            if (i < ls) return i;
        }
        if (s <= ls) {  // then t's own item
            Node cand = got ? combine(acc, nd[t].self) : nd[t].self;
            if (!ok(cand, x)) return ls;
            acc = cand, got = true;
        }
        return ls + 1 + walkRight(B, s - ls - 1, x, acc, got);
    }

    // the first fail going left among t's items from its item e down (e >= size - 1: all of them); -1 if none
    LEETCODE_NO_SANITIZE static int walkLeft(int t, int e, const OkArg& x, Node& acc, bool& got) {
        if (!t || e < 0) return -1;  // empty, or all of it past r
        if (e >= nd[t].sz - 1) {  // all of it in range: absorb it whole if ok still holds
            Node cand = got ? combine(nd[t].agg, acc) : nd[t].agg;
            if (ok(cand, x)) {
                acc = cand, got = true;
                return -1;
            }
        }
        push(t);
        int A = nd[t].L, B = nd[t].R, ls = nd[A].sz;
        if (e > ls) {  // the right subtree first
            int i = walkLeft(B, e - ls - 1, x, acc, got);
            if (i >= 0) return ls + 1 + i;
        }
        if (e >= ls) {  // then t's own item
            Node cand = got ? combine(nd[t].self, acc) : nd[t].self;
            if (!ok(cand, x)) return ls;
            acc = cand, got = true;
        }
        return walkLeft(A, e, x, acc, got);
    }
    // ---- end of walks ----
};
