// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/generic-seg-trees/GenericLazyDynamicSeg.complex.debug.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// e.g. long long, char, pair, struct, ...
using RawVal = char;

struct Node {
    long long cnt[26];  // how many of each letter
    long long len;
    Node() {  // can make an empty constructor which runs every time a Node is made
        for (int c = 0; c < 26; c++) cnt[c] = 0;  // (the other fields are always set before they're read)
    }
};

// We never need to worry about initializing empty tags or anything, these tags come in via rangeUpdate(l, r, tag) calls
// or when pushed down from parents
struct Tag {
    bool assign;  // every element becomes letter, if set
    char letter;
    int shift;  // then every letter moves this many places on, z wrapping to a (0..25; 0 = none)
};

// how a node shows in the Generic seg tree visualizer tab
string nodeStr(const Node& node) {
    string res = "len=" + to_string(node.len) + " letters:";
    for (int c = 0; c < 26; c++) if (node.cnt[c])
        res += " " + string(1, char('a' + c)) + "=" + to_string(node.cnt[c]);
    return res;
    return "?";
}

// how a tag shows in the Generic seg tree visualizer tab
string tagStr(const Tag& tag) {
    return "assign=" + to_string(tag.assign) + " letter=" + string(1, tag.letter) + " shift=" + to_string(tag.shift);
    return "?";
}

Node leaf(const RawVal& v, long long i) {
    Node res;
    res.cnt[v - 'a'] = 1;
    res.len = 1;
    return res;
}

Node combine(const Node& left, const Node& right) {
    Node res;
    for (int c = 0; c < 26; c++) res.cnt[c] = left.cnt[c] + right.cnt[c];
    res.len = left.len + right.len;
    return res;
}

// the Node of lo..hi where nothing was ever set (every element the starting value, e.g. 0)
Node blank(long long lo, long long hi) {
    Node res;  // (no letters: every count 0)
    res.len = hi - lo + 1;
    return res;
}

// return a new node: this node after tag is applied to it
// this function is never called with a tag that never existed, but tags can have things like pending false values or
// pending no-ops (for instance two lazy bools canceling) and we still need to check for this and no-op (could just
// return original node)
Node apply(Node node, const Tag& tag) {
    // This is NOT mutating since node is taken by value in the arg, we can also just make a new node if needed
    if (tag.assign) {
        for (int c = 0; c < 26; c++) node.cnt[c] = 0;
        node.cnt[tag.letter - 'a'] = node.len;
    }
    if (tag.shift) {
        rotate(node.cnt, node.cnt + 26 - tag.shift, node.cnt + 26);  // (letter c's count moves to c + shift)
    }
    return node;
}

// a tag that is the old tag, then the new tag
Tag compose(Tag old, const Tag& newer) {
    // This is NOT mutating since old is taken by value in the arg, we can also just make a new tag if needed
    if (newer.assign) return newer;  // (a later assign wipes out everything before it)
    old.shift = (old.shift + newer.shift) % 26;  // (shifts add up, still after old's assign if it had one)
    return old;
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
    return node.cnt[x.first - 'a'] < x.second;  // (fewer than k so far: the walks stop at the k-th)
}
// ---- end of walks ----

struct LazyDynamicSeg {
    long long lo, hi;
    vector<Node> t;
    vector<int> L, R;  // children; 0 = never touched, every element there still blank
    vector<Tag> lz;
    vector<char> tagged;  // tagged[nodeI]: lz[nodeI] is pending for nodeI's children

    // indices lo..hi (e.g. 0..1e18, negative is fine), every element starting as blank says; needs lo <= hi
    LazyDynamicSeg(long long lo, long long hi) : lo(lo), hi(hi) {
        if (lo > hi) throw out_of_range("LazyDynamicSeg: needs lo <= hi");
        // node 0 stands for every child never touched; the root is node 1
        t = {Node(), blank(lo, hi)}, L = {0, 0}, R = {0, 0};
        lz = {Tag(), Tag()}, tagged = {0, 0};
#ifdef SEG_VIZ
        _vizBrute.initBlank(lo, hi);  // (the visualizer's brute-force copy; nothing without SEG_VIZ)
#endif
        _show("build");
    }

    static long long _mid(long long tl, long long tr) { return tl + (tr - tl) / 2; }

    int _make(long long tl, long long tr) {
        t.push_back(blank(tl, tr)), L.push_back(0), R.push_back(0);
        lz.push_back(Tag()), tagged.push_back(0);
        int nodeI = t.size() - 1;
        _trace(nodeI, tl, tr, "made: never touched before, so it starts blank, " + nodeStr(t[nodeI]));
        return nodeI;
    }

    // nodeI's left (or right) child, made first if it was never touched
    int _child(int nodeI, long long tl, long long tr, bool right) {
        long long tm = _mid(tl, tr);
        if (right) {
            if (!R[nodeI]) { int c = _make(tm + 1, tr); R[nodeI] = c; }
            return R[nodeI];
        }
        if (!L[nodeI]) { int c = _make(tl, tm); L[nodeI] = c; }
        return L[nodeI];
    }

    Node _at(int nodeI, long long tl, long long tr) { return nodeI ? t[nodeI] : blank(tl, tr); }

    void _pull(int nodeI, long long tl, long long tr) {
        long long tm = _mid(tl, tr);
        t[nodeI] = combine(_at(L[nodeI], tl, tm), _at(R[nodeI], tm + 1, tr));
    }

    // the tag reaches this node now, and is remembered for its children
    void _applyTag(int nodeI, long long tl, long long tr, const Tag& tag) {
        t[nodeI] = apply(t[nodeI], tag);
        if (tagged[nodeI]) lz[nodeI] = compose(lz[nodeI], tag);
        else lz[nodeI] = tag, tagged[nodeI] = 1;
        _trace(nodeI, tl, tr, "applied tag " + tagStr(tag) + ": node is now " + nodeStr(t[nodeI]));
    }

    // hands nodeI's pending tag to its children (making them if they were never touched)
    void _pushDown(int nodeI, long long tl, long long tr) {
        if (!tagged[nodeI]) return;
        Tag tag = lz[nodeI];
        tagged[nodeI] = 0;  // (cleared first, so the step below already shows it gone)
        _trace(nodeI, tl, tr, "pushing tag " + tagStr(tag) + " down");
        long long tm = _mid(tl, tr);
        int left = _child(nodeI, tl, tr, false), right = _child(nodeI, tl, tr, true);
        _applyTag(left, tl, tm, tag);
        _applyTag(right, tm + 1, tr, tag);
    }

    void _pointAssign(int nodeI, long long tl, long long tr, long long i, const RawVal& val) {
        _trace(nodeI, tl, tr, "pointAssign: visiting");
        if (tl == tr) {
            t[nodeI] = leaf(val, i);
            _trace(nodeI, tl, tr, "leaf is now " + nodeStr(t[nodeI]));
            return;
        }
        _pushDown(nodeI, tl, tr);
        long long tm = _mid(tl, tr);
        if (i <= tm) _pointAssign(_child(nodeI, tl, tr, false), tl, tm, i, val);
        else _pointAssign(_child(nodeI, tl, tr, true), tm + 1, tr, i, val);
        _pull(nodeI, tl, tr);
        _trace(nodeI, tl, tr, "pulled: " + nodeStr(t[nodeI]));
    }

    Node _query(int nodeI, long long tl, long long tr, long long l, long long r) {
        if (l <= tl && tr <= r) {
            Node node = _at(nodeI, tl, tr);
            if (nodeI) _trace(nodeI, tl, tr, "fully inside: use " + nodeStr(node));
            return node;
        }
        if (!nodeI) return blank(max(l, tl), min(r, tr));  // never touched: every element still blank, no node to visit
        _pushDown(nodeI, tl, tr);
        long long tm = _mid(tl, tr);
        if (r <= tm) {
            _trace(nodeI, tl, tr, "only the left child overlaps");
            return _query(L[nodeI], tl, tm, l, r);
        }
        if (l > tm) {
            _trace(nodeI, tl, tr, "only the right child overlaps");
            return _query(R[nodeI], tm + 1, tr, l, r);
        }
        _trace(nodeI, tl, tr, "splits into both children");
        Node leftResult = _query(L[nodeI], tl, tm, l, r);
        Node rightResult = _query(R[nodeI], tm + 1, tr, l, r);
        Node res = combine(leftResult, rightResult);
        _trace(nodeI, tl, tr, "combined " + nodeStr(leftResult) + " and " + nodeStr(rightResult) + " into " + nodeStr(res));
        return res;
    }

    void _rangeUpdate(int nodeI, long long tl, long long tr, long long l, long long r, const Tag& tag) {
        if (l <= tl && tr <= r) {
            _trace(nodeI, tl, tr, "fully inside");
            _applyTag(nodeI, tl, tr, tag);
            return;
        }
        long long tm = _mid(tl, tr);
        _trace(nodeI, tl, tr, string("partly inside: down into ") + (l <= tm && tm < r ? "both children" : r <= tm ? "the left child" : "the right child"));
        _pushDown(nodeI, tl, tr);
        if (l <= tm) _rangeUpdate(_child(nodeI, tl, tr, false), tl, tm, l, r, tag);
        if (r > tm) _rangeUpdate(_child(nodeI, tl, tr, true), tm + 1, tr, l, r, tag);
        _pull(nodeI, tl, tr);
        _trace(nodeI, tl, tr, "pulled: " + nodeStr(t[nodeI]));
    }

    // The Generic seg tree visualizer tab listens to these two (it compiles with SEG_VIZ): every node a call visits, and
    // the tree after each operation. On their own they do nothing
    void _trace([[maybe_unused]] int nodeI, [[maybe_unused]] long long tl, [[maybe_unused]] long long tr, [[maybe_unused]] const string& what) {
#ifdef SEG_VIZ
        segVizStep(this, "LazyDynamicSeg", (long long)t.size() - 1, nodeI, tl, tr, what, [&] { return _vizTree(); });
#endif
    }

    void _show([[maybe_unused]] const string& op) {
#ifdef SEG_VIZ
        segVizOp(this, "LazyDynamicSeg", (long long)t.size() - 1, op, [&] { return _vizTree(); }, [&] { return _vizCheck(); });
#endif
    }
#ifdef SEG_VIZ
    // the visualizer's brute-force check: a plain copy of the array, every operation replayed on it with your functions
    SegVizBrute<RawVal, Node, Tag> _vizBrute{
        [](const RawVal& v, long long i) { return leaf(v, i); },
        [](const Node& a, const Node& b) { return combine(a, b); },
        [](long long l, long long r) { return blank(l, r); },
        [](const Node& x, const Tag& tag) { return ::apply(x, tag); },
        [](const Tag& a, const Tag& b) { return compose(a, b); }};

    // after an operation: every node against the copy, as JSON (segVizCheckJson); empty when there is no copy
    string _vizCheck() {
        if (!_vizBrute.on) return "";
        long long checked = 0;
        int nBad = 0;
        string bad;
        vector<const Tag*> above;  // the tags waiting over the node being walked, oldest last
        auto walk = [&](auto&& self, int nodeI, long long tl, long long tr) -> void {
            if (!nodeI) return;
            Node node = t[nodeI];
            for (int j = (int)above.size() - 1; j >= 0; j--) node = ::apply(node, *above[j]);
            string want = nodeStr(_vizBrute.fold(tl, tr)), got = nodeStr(node);
            checked++;
            if (want != got && nBad++ < 8) bad += string(bad.empty() ? "" : ",") + "[" + to_string(nodeI) + "," + segVizQ(want) + "," + segVizQ(got) + "]";
            if (tagged[nodeI]) above.push_back(&lz[nodeI]);
            long long tm = _mid(tl, tr);
            self(self, L[nodeI], tl, tm);
            self(self, R[nodeI], tm + 1, tr);
            if (tagged[nodeI]) above.pop_back();
        };
        walk(walk, 1, lo, hi);
        string want = _vizBrute.queried ? nodeStr(_vizBrute.fold(_vizBrute.ql, _vizBrute.qr)) : "";
        string json = segVizCheckJson(checked, bad, _vizBrute.queried, want, _vizBrute.qgot);
        _vizBrute.queried = false;
        return json;
    }
#endif

#ifdef SEG_VIZ
    // the tree as the visualizer draws it: every node made as [id, tl, tr, its Node, its pending tag or null, left id,
    // right id] (0: never touched), and the array as getAllPieces gives it, [l, r, Node]
    string _vizTree() {
        string nodes, elems;
        auto walk = [&](auto&& self, int nodeI, long long tl, long long tr) -> void {
            if (!nodeI) return;
            nodes += string(nodes.empty() ? "" : ",") + "[" + to_string(nodeI) + "," + segVizQ(to_string(tl)) + "," + segVizQ(to_string(tr)) + "," +
                     segVizQ(nodeStr(t[nodeI])) + "," + (tagged[nodeI] ? segVizQ(tagStr(lz[nodeI])) : string("null")) + "," + to_string(L[nodeI]) + "," + to_string(R[nodeI]) + "]";
            long long tm = _mid(tl, tr);
            self(self, L[nodeI], tl, tm);
            self(self, R[nodeI], tm + 1, tr);
        };
        walk(walk, 1, lo, hi);
        for (auto& [pl, pr, node] : _pieces())
            elems += string(elems.empty() ? "" : ",") + "[" + segVizQ(to_string(pl)) + "," + segVizQ(to_string(pr)) + "," + segVizQ(nodeStr(node)) + "]";
        return "{\"nodes\":[" + nodes + "],\"elems\":[" + elems + "]}";
    }
#endif

    vector<tuple<long long, long long, Node>> _pieces() {
        vector<tuple<long long, long long, Node>> res;
        // g: the tags from above that were never pushed down to nodeI (carried, so reading makes no nodes)
        auto walk = [&](auto&& self, int nodeI, long long tl, long long tr, const Tag* g) -> void {
            if (!nodeI || tl == tr || !(L[nodeI] || R[nodeI])) {
                Node node = _at(nodeI, tl, tr);
                res.emplace_back(tl, tr, g ? ::apply(node, *g) : node);
                return;
            }
            Tag own;
            if (tagged[nodeI]) {
                own = g ? compose(lz[nodeI], *g) : lz[nodeI];
                g = &own;
            }
            long long tm = _mid(tl, tr);
            self(self, L[nodeI], tl, tm, g);
            self(self, R[nodeI], tm + 1, tr, g);
        };
        walk(walk, 1, lo, hi, nullptr);
        return res;
    }

    // a[i] = val; needs lo <= i <= hi, else out_of_range
    void pointAssign(long long i, const RawVal& val) {
        if (i < lo || i > hi) throw out_of_range("pointAssign: needs lo <= i <= hi");
#ifdef SEG_VIZ
        segVizRawSet(this, i, val);  // (the visualizer keeps the raw values and its brute-force copy; nothing without SEG_VIZ)
        _vizBrute.assign(i, val);
#endif
        _pointAssign(1, lo, hi, i, val);
        _show("pointAssign(" + to_string(i) + ") -> " + nodeStr(leaf(val, i)));
    }

    // the Node of a[i]; needs lo <= i <= hi, else out_of_range
    Node pointGet(long long i) {
        if (i < lo || i > hi) throw out_of_range("pointGet: needs lo <= i <= hi");
        Node res = _query(1, lo, hi, i, i);
        _show("pointGet(" + to_string(i) + ") -> " + nodeStr(res));
        return res;
    }

    // the Node of a[l..r]; needs lo <= l <= r <= hi, else out_of_range
    Node rangeQuery(long long l, long long r) {
        if (l < lo || r > hi || l > r) throw out_of_range("rangeQuery: needs lo <= l <= r <= hi");
        Node res = _query(1, lo, hi, l, r);
#ifdef SEG_VIZ
        _vizBrute.query(l, r, nodeStr(res));
#endif
        _show("rangeQuery(" + to_string(l) + ", " + to_string(r) + ") -> " + nodeStr(res));
        return res;
    }

    // the Node of the whole array
    Node rangeQueryAll() { return t[1]; }

    // the whole array as pieces, left to right: {l, r, Node} covering lo..hi, where Node is the Node of a[l..r] (what
    // rangeQuery(l, r) returns). l == r for an element changed on its own; a longer piece is a stretch the tree never
    // split (untouched, or only ever updated as a whole). O(the number of nodes made), at most O(Q log U) after Q updates
    vector<tuple<long long, long long, Node>> getAllPieces() {
        auto res = _pieces();
        _show("getAllPieces() -> " + to_string(res.size()) + " pieces");
        return res;
    }

    // tag applied to every element of a[l..r]; needs lo <= l <= r <= hi, else out_of_range
    void rangeUpdate(long long l, long long r, const Tag& tag) {
        if (l < lo || r > hi || l > r) throw out_of_range("rangeUpdate: needs lo <= l <= r <= hi");
#ifdef SEG_VIZ
        segVizRawUnknown(this, l, r);  // (the visualizer keeps the raw values and its brute-force copy; nothing without SEG_VIZ)
        _vizBrute.update(l, r, tag);
#endif
        _rangeUpdate(1, lo, hi, l, r, tag);
        _show("rangeUpdate(" + to_string(l) + ", " + to_string(r) + ", " + tagStr(tag) + ")");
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
    long long firstFailRight(long long l, const OkArg& x) {
        if (l < lo || l > hi) throw out_of_range("firstFailRight: needs lo <= l <= hi");
        Node acc;  // the Node of everything absorbed so far, a[l..] (got: there is some yet)
        bool got = false;
        long long res = _firstFailRight(1, lo, hi, l, x, acc, got);
        _show("firstFailRight(" + to_string(l) + ") -> " + to_string(res));
        return res;
    }

    // the last i <= r where ok(rangeQuery(i, r), x) is false, or lo - 1; needs lo <= r <= hi, else out_of_range
    long long firstFailLeft(long long r, const OkArg& x) {
        if (r < lo || r > hi) throw out_of_range("firstFailLeft: needs lo <= r <= hi");
        Node acc;  // the Node of everything absorbed so far, a[..r] (got: there is some yet)
        bool got = false;
        long long res = _firstFailLeft(1, lo, hi, r, x, acc, got);
        _show("firstFailLeft(" + to_string(r) + ") -> " + to_string(res));
        return res;
    }

    // (nodeI = 0: never touched, every element there still blank)
    long long _firstFailRight(int nodeI, long long tl, long long tr, long long l, const OkArg& x, Node& acc, bool& got) {
        if (tr < l) {
            _trace(nodeI, tl, tr, "all of it before l: skip");
            return hi + 1;
        }
        if (l <= tl) {
            Node node = _at(nodeI, tl, tr);
            Node cand = got ? combine(acc, node) : node;
            if (ok(cand, x)) {
                acc = cand, got = true;
                _trace(nodeI, tl, tr, "ok holds on " + nodeStr(cand) + ": absorb all of it");
                return hi + 1;
            }
            if (tl == tr) {
                _trace(nodeI, tl, tr, "ok fails on " + nodeStr(cand) + ": the answer is " + to_string(tl));
                return tl;
            }
            _trace(nodeI, tl, tr, "ok fails on " + nodeStr(cand) + ": look inside, the left half first");
        } else {
            _trace(nodeI, tl, tr, "cut by l: look inside, the left half first");
        }
        _pushDown(nodeI, tl, tr);
        long long tm = _mid(tl, tr);
        long long i = _firstFailRight(L[nodeI], tl, tm, l, x, acc, got);
        return i <= hi ? i : _firstFailRight(R[nodeI], tm + 1, tr, l, x, acc, got);
    }

    long long _firstFailLeft(int nodeI, long long tl, long long tr, long long r, const OkArg& x, Node& acc, bool& got) {
        if (tl > r) {
            _trace(nodeI, tl, tr, "all of it past r: skip");
            return lo - 1;
        }
        if (tr <= r) {
            Node node = _at(nodeI, tl, tr);
            Node cand = got ? combine(node, acc) : node;
            if (ok(cand, x)) {
                acc = cand, got = true;
                _trace(nodeI, tl, tr, "ok holds on " + nodeStr(cand) + ": absorb all of it");
                return lo - 1;
            }
            if (tl == tr) {
                _trace(nodeI, tl, tr, "ok fails on " + nodeStr(cand) + ": the answer is " + to_string(tl));
                return tl;
            }
            _trace(nodeI, tl, tr, "ok fails on " + nodeStr(cand) + ": look inside, the right half first");
        } else {
            _trace(nodeI, tl, tr, "cut by r: look inside, the right half first");
        }
        _pushDown(nodeI, tl, tr);
        long long tm = _mid(tl, tr);
        long long i = _firstFailLeft(R[nodeI], tm + 1, tr, r, x, acc, got);
        return i >= lo ? i : _firstFailLeft(L[nodeI], tl, tm, r, x, acc, got);
    }
    // ---- end of walks ----
};

#define LAZY 1
#define DYNAMIC 1
#define BIG 0
#define THROWS 0

static mt19937_64 R(7);
static long long rr(long long a, long long b) { return a + (long long)(R() % (unsigned long long)(b - a + 1)); }
static RawVal value() { return sizeof(RawVal) == 1 ? RawVal('a' + R() % 26) : RawVal(rr(-9, 9)); }
static Tag tag() { Tag g; g.assign = R() % 2; g.letter = 'a' + R() % 26; g.shift = R() % 26; return g; }
int main() {
#if DYNAMIC
  LazyDynamicSeg s(0, 15);
  s.pointAssign(3, value());
#else
  vector<RawVal> a(6); for (auto& x : a) x = value();
  LazyDynamicSeg s(a);
  s.pointAssign(2, value());
#endif
#if LAZY
  s.rangeUpdate(1, 4, tag());
#endif
  s.rangeQuery(0, 3);
  cout << "done\n";
#if BIG
#if DYNAMIC
  LazyDynamicSeg b(0, 1000000000); for (int i = 0; i < 100; i++) b.pointAssign(rr(0, 1000000000), value());
#else
  vector<RawVal> big(200, value()); LazyDynamicSeg b(big);
#endif
#endif
#if THROWS
  s.rangeQuery(3, 1);
#endif
}
