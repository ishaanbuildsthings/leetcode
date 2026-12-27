// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/generic-seg-trees/GenericLazyDynamicSeg.complex.fast.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// FAST MODE drawbacks compared with GenericLazyDynamicSeg.complex.cpp:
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
    // long long cnt[26];  // how many of each letter
    // long long len;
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

LEETCODE_NO_SANITIZE Node leaf(const RawVal& v, long long i) {
    // Node res;
    // res.cnt[v - 'a'] = 1;
    // res.len = 1;
    // return res;
}

LEETCODE_NO_SANITIZE Node combine(const Node& left, const Node& right) {
    // Node res;
    // for (int c = 0; c < 26; c++) res.cnt[c] = left.cnt[c] + right.cnt[c];
    // res.len = left.len + right.len;
    // return res;
}

// the Node of lo..hi where nothing was ever set (every element the starting value, e.g. 0)
LEETCODE_NO_SANITIZE Node blank(long long lo, long long hi) {
    // Node res;  // (no letters: every count 0)
    // res.len = hi - lo + 1;
    // return res;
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
    // }
    // if (tag.shift) {
    //     rotate(node.cnt, node.cnt + 26 - tag.shift, node.cnt + 26);  // (letter c's count moves to c + shift)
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


struct LazyDynamicSeg {
    long long lo, hi;
    HotVector<Node> t;
    HotVector<int> L, R; // children; 0 = never touched, every element there still the starting value
    HotVector<Tag> lz;
    HotVector<char> tagged; // tagged[k]: lz[k] is pending for node k's children
    int root;

    // indices lo..hi (e.g. 0..1e18, negative is fine), every element starting as blank says; needs lo <= hi
    LEETCODE_NO_SANITIZE LazyDynamicSeg(long long lo, long long hi) : lo(lo), hi(hi) {
        if (lo > hi) throw out_of_range("LazyDynamicSeg: needs lo <= hi");
        t.push_back(Node()), L.push_back(0), R.push_back(0), lz.push_back(Tag()), tagged.push_back(0);
        root = make(lo, hi);
    }

    LEETCODE_NO_SANITIZE int make(long long nl, long long nr) {
        t.push_back(blank(nl, nr)), L.push_back(0), R.push_back(0), lz.push_back(Tag()), tagged.push_back(0);
        return t.size() - 1;
    }

    LEETCODE_NO_SANITIZE void applyAt(int k, const Tag& tag) {
        t[k] = apply(t[k], tag);
        if (tagged[k]) lz[k] = compose(lz[k], tag);
        else lz[k] = tag, tagged[k] = 1;
    }

    // hands node k's pending tag to its children (making them if they were never touched)
    LEETCODE_NO_SANITIZE void push(int k, long long nl, long long nr) {
        if (!tagged[k]) return;
        long long m = mid(nl, nr);
        if (!L[k]) { int c = make(nl, m); L[k] = c; }
        if (!R[k]) { int c = make(m + 1, nr); R[k] = c; }
        Tag g = lz[k];
        applyAt(L[k], g), applyAt(R[k], g);
        tagged[k] = 0;
    }

    LEETCODE_NO_SANITIZE void pull(int k, long long nl, long long nr) {
        long long m = mid(nl, nr);
        t[k] = combine(at(L[k], nl, m), at(R[k], m + 1, nr));
    }

    LEETCODE_NO_SANITIZE void updateRec(int k, long long nl, long long nr, long long l, long long r, const Tag& tag) {
        if (l <= nl && nr <= r) return applyAt(k, tag);
        push(k, nl, nr);
        long long m = mid(nl, nr);
        if (l <= m) {
            if (!L[k]) { int c = make(nl, m); L[k] = c; }
            updateRec(L[k], nl, m, l, r, tag);
        }
        if (r > m) {
            if (!R[k]) { int c = make(m + 1, nr); R[k] = c; }
            updateRec(R[k], m + 1, nr, l, r, tag);
        }
        pull(k, nl, nr);
    }

    LEETCODE_NO_SANITIZE Node at(int k, long long nl, long long nr) { return k ? t[k] : blank(nl, nr); }

    LEETCODE_NO_SANITIZE static long long mid(long long nl, long long nr) { return nl + (nr - nl) / 2; }

    LEETCODE_NO_SANITIZE void setRec(int k, long long nl, long long nr, long long i, const RawVal& v) {
        if (nl == nr) return void(t[k] = leaf(v, i));
        push(k, nl, nr);
        long long m = mid(nl, nr);
        if (i <= m) {
            if (!L[k]) { int c = make(nl, m); L[k] = c; }
            setRec(L[k], nl, m, i, v);
        } else {
            if (!R[k]) { int c = make(m + 1, nr); R[k] = c; }
            setRec(R[k], m + 1, nr, i, v);
        }
        pull(k, nl, nr);
    }

    LEETCODE_NO_SANITIZE Node queryRec(int k, long long nl, long long nr, long long l, long long r) {
        if (l <= nl && nr <= r) return at(k, nl, nr);
        if (!k) return blank((l > nl ? l : nl), (r < nr ? r : nr));
        push(k, nl, nr);
        long long m = mid(nl, nr);
        if (r <= m) return queryRec(L[k], nl, m, l, r);
        if (l > m) return queryRec(R[k], m + 1, nr, l, r);
        return combine(queryRec(L[k], nl, m, l, r), queryRec(R[k], m + 1, nr, l, r));
    }

    // a[i] = val; needs lo <= i <= hi, else out_of_range
    LEETCODE_NO_SANITIZE void pointAssign(long long i, const RawVal& val) {
        if (i < lo || i > hi) throw out_of_range("pointAssign: needs lo <= i <= hi");
        setRec(root, lo, hi, i, val);
    }

    // the Node of a[i]; needs lo <= i <= hi, else out_of_range
    LEETCODE_NO_SANITIZE Node pointGet(long long i) {
        if (i < lo || i > hi) throw out_of_range("pointGet: needs lo <= i <= hi");
        return queryRec(root, lo, hi, i, i);
    }

    // the Node of a[l..r]; needs lo <= l <= r <= hi, else out_of_range
    LEETCODE_NO_SANITIZE Node rangeQuery(long long l, long long r) {
        if (l < lo || r > hi || l > r) throw out_of_range("rangeQuery: needs lo <= l <= r <= hi");
        return queryRec(root, lo, hi, l, r);
    }

    // the Node of the whole array
    LEETCODE_NO_SANITIZE Node rangeQueryAll() { return t[root]; }

    // the whole array as pieces, left to right: {l, r, node} covering lo..hi, where node is the Node of a[l..r] (what
    // rangeQuery(l, r) returns). l == r for an element changed on its own; a longer piece is a stretch the tree never
    // split (untouched, or only ever updated as a whole), so it comes out in one piece instead of element by element.
    // O(the number of nodes made), at most O(Q log U) after Q updates
    //     for (auto& [l, r, node] : seg.getAllPieces()) ...
    LEETCODE_NO_SANITIZE vector<tuple<long long, long long, Node>> getAllPieces() {
        vector<tuple<long long, long long, Node>> res;
        // g: the tags from above that were never pushed down to k (carried, so reading makes no nodes)
        auto walk = [&](auto&& self, int k, long long nl, long long nr, const Tag* g) -> void {
            if (!k || nl == nr || !(L[k] || R[k])) {
                Node node = at(k, nl, nr);
                res.emplace_back(nl, nr, g ? apply(node, *g) : node);
                return;
            }
            Tag own;
            if (tagged[k]) {
                own = g ? compose(lz[k], *g) : lz[k];
                g = &own;
            }
            long long m = mid(nl, nr);
            self(self, L[k], nl, m, g);
            self(self, R[k], m + 1, nr, g);
        };
        walk(walk, root, lo, hi, nullptr);
        return res;
    }

    // tag applied to every element of a[l..r]; needs lo <= l <= r <= hi, else out_of_range
    LEETCODE_NO_SANITIZE void rangeUpdate(long long l, long long r, const Tag& tag) {
        if (l < lo || r > hi || l > r) throw out_of_range("rangeUpdate: needs lo <= l <= r <= hi");
        updateRec(root, lo, hi, l, r, tag);
    }

    // ---- walks: firstFailRight / firstFailLeft (the site's walks checkbox) ----
    // Walks: grow a range from one fixed end and find where ok (the function you fill in at the top) stops holding.
    // O(log U) calls to ok, combine and blank.
    //
    // Both return an index, never a Node or a value:
    //   firstFailRight(l, x)  the first i >= l where ok(rangeQuery(l, i), x) is false, or hi + 1 if there's none
    //   firstFailLeft(r, x)   the last i <= r where ok(rangeQuery(i, r), x) is false, or lo - 1 if there's none
    // You get l (or r) back when ok already fails on that one element. ok holds on everything before the answer (i - 1
    // or i + 1 is the last good end; that's l - 1 or r + 1, an empty range, when you got l or r back).
    //
    // There's no counter to keep. A walk written by hand for the k-th one from l keeps one: seen = 0, skip a whole node
    // while seen + (its count) < k, then seen += (its count). The node ok gets is everything from l combined, so its
    // count already is seen plus the next piece, and ok is just:
    //     return node.cnt < x;  (cnt: whatever field of your Node counts them, x: the k)
    //
    // With the example ok above:
    //   seg.firstFailRight(l, {'e', k})  the k-th 'e' at or after l (hi + 1 if none)
    //   seg.firstFailLeft(r, {'e', k})   the k-th 'e' at or before r, counting leftward (lo - 1 if none)
    // Other oks for the example Node:
    //   for (int c = 0; c < 26; c++) if (!node.cnt[c]) return true; return false;  (a letter is still missing)
    //     seg.firstFailRight(l, x)  the first i >= l where a[l..i] holds every letter, x unused (hi + 1 if none)
    //
    // the first i >= l where ok(rangeQuery(l, i), x) is false, or hi + 1; needs lo <= l <= hi, else out_of_range
    LEETCODE_NO_SANITIZE long long firstFailRight(long long l, const OkArg& x) {
        if (l < lo || l > hi) throw out_of_range("firstFailRight: needs lo <= l <= hi");
        Node acc;  // the Node of everything absorbed so far, a[l..] (got: there is some yet)
        bool got = false;
        return walkRight(root, lo, hi, l, x, acc, got);
    }

    // the last i <= r where ok(rangeQuery(i, r), x) is false, or lo - 1; needs lo <= r <= hi, else out_of_range
    LEETCODE_NO_SANITIZE long long firstFailLeft(long long r, const OkArg& x) {
        if (r < lo || r > hi) throw out_of_range("firstFailLeft: needs lo <= r <= hi");
        Node acc;  // the Node of everything absorbed so far, a[..r] (got: there is some yet)
        bool got = false;
        return walkLeft(root, lo, hi, r, x, acc, got);
    }

    // node k covers nl..nr (k = 0: never touched, every element there still blank)
    LEETCODE_NO_SANITIZE long long walkRight(int k, long long nl, long long nr, long long l, const OkArg& x, Node& acc, bool& got) {
        if (nr < l) return hi + 1;  // all of it before l
        if (l <= nl) {  // all of it in range: absorb it whole if ok still holds
            Node node = at(k, nl, nr);
            Node cand = got ? combine(acc, node) : node;
            if (ok(cand, x)) {
                acc = cand, got = true;
                return hi + 1;
            }
            if (nl == nr) return nl;  // a single element, and ok fails on it
        }
        push(k, nl, nr);  // (k = 0 never has a tag)
        long long m = mid(nl, nr);  // cut by l, or ok fails somewhere inside: the left half first
        long long i = walkRight(L[k], nl, m, l, x, acc, got);
        return i <= hi ? i : walkRight(R[k], m + 1, nr, l, x, acc, got);
    }

    LEETCODE_NO_SANITIZE long long walkLeft(int k, long long nl, long long nr, long long r, const OkArg& x, Node& acc, bool& got) {
        if (nl > r) return lo - 1;  // all of it past r
        if (nr <= r) {  // all of it in range: absorb it whole if ok still holds
            Node node = at(k, nl, nr);
            Node cand = got ? combine(node, acc) : node;
            if (ok(cand, x)) {
                acc = cand, got = true;
                return lo - 1;
            }
            if (nl == nr) return nl;  // a single element, and ok fails on it
        }
        push(k, nl, nr);  // (k = 0 never has a tag)
        long long m = mid(nl, nr);  // cut by r, or ok fails somewhere inside: the right half first
        long long i = walkLeft(R[k], m + 1, nr, r, x, acc, got);
        return i >= lo ? i : walkLeft(L[k], nl, m, r, x, acc, got);
    }
    // ---- end of walks ----
};
