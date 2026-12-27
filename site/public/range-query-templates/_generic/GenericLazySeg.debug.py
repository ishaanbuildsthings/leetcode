# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/generic-seg-trees/GenericLazySeg.debug.py

DEBUG = True  # print the tree after every operation
TRACE = False  # also print every node the recursion visits
PRINT_FULL_TREE_UP_TO_N_OTHERWISE_SIMPLIFIED = 64  # longer arrays only print the operation line, not the tree

# e.g. int, str, tuple, ...
RawVal = int

# or can replace this Node type with an entire Node class and it works
Node = tuple

# a pending update to every element of a segment, e.g. add
# We never need to worry about initializing empty tags or anything, these tags come in via rangeUpdate(l, r, tag) calls
# or when pushed down from parents
Tag = int


# how a node prints in the debug output
def nodeStr(node: Node) -> str:
    # return f"tot={node[0]} mn={node[1]}"
    return str(node)


# how a tag prints in the debug output
def tagStr(tag: Tag) -> str:
    # return f"add={tag}"
    return str(tag)


def leaf(v: RawVal, i: int) -> Node:
    # return (v, v, 1)
    pass


def combine(left: Node, right: Node) -> Node:
    # return (left[0] + right[0], min(left[1], right[1]), left[2] + right[2])
    pass


# return a new node: this node after tag is applied to it this function is never called with a tag that never existed,
# but tags can have things like pending false values or pending no-ops (for instance two lazy bools canceling) and we
# still need to check for this and no-op (could just return original node)
def apply(node: Node, tag: Tag) -> Node:
    # return (node[0] + tag * node[2], node[1] + tag, node[2])
    pass


# a tag that is the old tag, then the new tag
def compose(old: Tag, newer: Tag) -> Tag:
    # return old + newer
    pass

# ---- walks: ok, the condition firstFailRight / firstFailLeft test (the site's walks checkbox) ----
# The condition the walks test. node: the combined Node of the range a walk has grown so far (a[l..i] for
# firstFailRight, a[i..r] for firstFailLeft), the same Node rangeQuery returns. x: what you passed to the walk (a bound,
# a k, a budget, ...). As the range grows, ok must hold for a while and then fail for good.
def ok(node: Node, x) -> bool:
    # return node[1] >= x  # (every a[i] so far is >= x: the walks stop at the first a[i] < x)
    pass
# ---- end of walks ----


class LazySeg:
    _NO_TAG = object()  # a pending-tag slot with nothing pending (so any tag value works, None too)

    def __init__(self, a, leaf, combine, apply, compose):
        self.n = n = len(a)
        self.leaf, self.combine, self.apply, self.compose = leaf, combine, apply, compose
        self.tree = [None] * (4 * n)
        self.lazy = [LazySeg._NO_TAG] * (4 * n)  # lazy[nodeI]: the tag pending for nodeI's children
        if n:
            self._build(1, 0, n - 1, a)
        self._show("build")

    def _build(self, nodeI, tl, tr, a):
        if tl == tr:
            self.tree[nodeI] = self.leaf(a[tl], tl)
            return
        tm = (tl + tr) // 2
        self._build(2 * nodeI, tl, tm, a)
        self._build(2 * nodeI + 1, tm + 1, tr, a)
        self._pull(nodeI)

    def _pull(self, nodeI):
        self.tree[nodeI] = self.combine(self.tree[2 * nodeI], self.tree[2 * nodeI + 1])

    # the tag reaches this node now, and is remembered for its children
    def _applyTag(self, nodeI, tl, tr, tag):
        self.tree[nodeI] = self.apply(self.tree[nodeI], tag)
        if tl < tr:
            old = self.lazy[nodeI]
            self.lazy[nodeI] = tag if old is LazySeg._NO_TAG else self.compose(old, tag)
        self._trace(nodeI, tl, tr, f"applied tag {tagStr(tag)}: node is now {nodeStr(self.tree[nodeI])}")

    def _pushDown(self, nodeI, tl, tr):
        tag = self.lazy[nodeI]
        if tag is LazySeg._NO_TAG:
            return
        self._trace(nodeI, tl, tr, f"pushing tag {tagStr(tag)} down")
        tm = (tl + tr) // 2
        self._applyTag(2 * nodeI, tl, tm, tag)
        self._applyTag(2 * nodeI + 1, tm + 1, tr, tag)
        self.lazy[nodeI] = LazySeg._NO_TAG

    def _trace(self, nodeI, tl, tr, what):
        if TRACE:
            print(f"{'    ' * (nodeI.bit_length() - 1)}[{tl},{tr}] {what}")

    def _show(self, op):
        if not DEBUG:
            return
        print(f"---- {op} ----")
        if 0 < self.n <= PRINT_FULL_TREE_UP_TO_N_OTHERWISE_SIMPLIFIED:
            self._showNode(1, 0, self.n - 1, 0)
            actual = [nodeStr(node) for node in self._actual(1, 0, self.n - 1, [])]
            print(f"each element, pending tags included: {actual}")
        print()

    def _showNode(self, nodeI, tl, tr, depth):
        tag = self.lazy[nodeI]
        pending = "" if tag is LazySeg._NO_TAG else f"  pending for children: {tagStr(tag)}"
        print(f"{'    ' * depth}[{tl},{tr}] {nodeStr(self.tree[nodeI])}{pending}")
        if tl < tr:
            tm = (tl + tr) // 2
            self._showNode(2 * nodeI, tl, tm, depth + 1)
            self._showNode(2 * nodeI + 1, tm + 1, tr, depth + 1)

    # what each element really is, without pushing anything: tags is every tag waiting above this node, oldest last
    def _actual(self, nodeI, tl, tr, tags):
        if tl == tr:
            node = self.tree[nodeI]
            for tag in reversed(tags):
                node = self.apply(node, tag)
            return [node]
        pending = self.lazy[nodeI]
        below = tags if pending is LazySeg._NO_TAG else tags + [pending]
        tm = (tl + tr) // 2
        return self._actual(2 * nodeI, tl, tm, below) + self._actual(2 * nodeI + 1, tm + 1, tr, below)

    def _pointGet(self, nodeI, tl, tr, i):
        self._trace(nodeI, tl, tr, "pointGet: visiting")
        if tl == tr:
            return self.tree[nodeI]
        self._pushDown(nodeI, tl, tr)
        tm = (tl + tr) // 2
        if i <= tm:
            return self._pointGet(2 * nodeI, tl, tm, i)
        return self._pointGet(2 * nodeI + 1, tm + 1, tr, i)

    def _pointAssign(self, nodeI, tl, tr, i, val):
        self._trace(nodeI, tl, tr, "pointAssign: visiting")
        if tl == tr:
            self.tree[nodeI] = self.leaf(val, i)
            self._trace(nodeI, tl, tr, f"leaf is now {nodeStr(self.tree[nodeI])}")
            return
        self._pushDown(nodeI, tl, tr)
        tm = (tl + tr) // 2
        if i <= tm:
            self._pointAssign(2 * nodeI, tl, tm, i, val)
        else:
            self._pointAssign(2 * nodeI + 1, tm + 1, tr, i, val)
        self._pull(nodeI)
        self._trace(nodeI, tl, tr, f"pulled: {nodeStr(self.tree[nodeI])}")

    def _rangeQuery(self, nodeI, tl, tr, l, r):
        if l <= tl and tr <= r:
            self._trace(nodeI, tl, tr, f"fully inside: use {nodeStr(self.tree[nodeI])}")
            return self.tree[nodeI]
        self._pushDown(nodeI, tl, tr)
        tm = (tl + tr) // 2
        if r <= tm:
            self._trace(nodeI, tl, tr, "only the left child overlaps")
            return self._rangeQuery(2 * nodeI, tl, tm, l, r)
        if l > tm:
            self._trace(nodeI, tl, tr, "only the right child overlaps")
            return self._rangeQuery(2 * nodeI + 1, tm + 1, tr, l, r)
        self._trace(nodeI, tl, tr, "splits into both children")
        leftResult = self._rangeQuery(2 * nodeI, tl, tm, l, r)
        rightResult = self._rangeQuery(2 * nodeI + 1, tm + 1, tr, l, r)
        res = self.combine(leftResult, rightResult)
        self._trace(nodeI, tl, tr, f"combined {nodeStr(leftResult)} and {nodeStr(rightResult)} into {nodeStr(res)}")
        return res

    def _rangeUpdate(self, nodeI, tl, tr, l, r, tag):
        if r < tl or l > tr:
            return
        if l <= tl and tr <= r:
            self._trace(nodeI, tl, tr, "fully inside")
            self._applyTag(nodeI, tl, tr, tag)
            return
        self._pushDown(nodeI, tl, tr)
        tm = (tl + tr) // 2
        self._rangeUpdate(2 * nodeI, tl, tm, l, r, tag)
        self._rangeUpdate(2 * nodeI + 1, tm + 1, tr, l, r, tag)
        self._pull(nodeI)
        self._trace(nodeI, tl, tr, f"pulled: {nodeStr(self.tree[nodeI])}")

    # how many elements
    def size(self):
        return self.n

    # the node of a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError("pointGet: needs 0 <= i < n")
        res = self._pointGet(1, 0, self.n - 1, i)
        self._show(f"pointGet({i}) -> {nodeStr(res)}")
        return res

    # a[i] = val; needs 0 <= i < n, else IndexError
    def pointAssign(self, i, val):
        if not 0 <= i < self.n:
            raise IndexError("pointAssign: needs 0 <= i < n")
        self._pointAssign(1, 0, self.n - 1, i, val)
        self._show(f"pointAssign({i}, {val})")

    # the node of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeQuery(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError("rangeQuery: needs 0 <= l <= r < n")
        res = self._rangeQuery(1, 0, self.n - 1, l, r)
        self._show(f"rangeQuery({l}, {r}) -> {nodeStr(res)}")
        return res

    # the node of the whole array; needs n >= 1, else IndexError
    def rangeQueryAll(self):
        if self.n == 0:
            raise IndexError("rangeQueryAll: needs n >= 1")
        return self.tree[1]

    # every element's node, left to right: [pointGet(0), ..., pointGet(n - 1)]; O(N), where n pointGets cost N log N.
    # Pushes every pending tag down to the leaves first
    def getAll(self):
        res = []

        def walk(nodeI, tl, tr):
            if tl == tr:
                res.append(self.tree[nodeI])
            else:
                self._pushDown(nodeI, tl, tr)
                tm = (tl + tr) // 2
                walk(2 * nodeI, tl, tm)
                walk(2 * nodeI + 1, tm + 1, tr)

        if self.n:
            walk(1, 0, self.n - 1)
        self._show(f"getAll() -> {len(res)} nodes")
        return res

    # tag applied to every element of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeUpdate(self, l, r, tag):
        if not 0 <= l <= r < self.n:
            raise IndexError("rangeUpdate: needs 0 <= l <= r < n")
        self._rangeUpdate(1, 0, self.n - 1, l, r, tag)
        self._show(f"rangeUpdate({l}, {r}, {tagStr(tag)})")

    # ---- walks: firstFailRight / firstFailLeft (the site's walks checkbox) ----
    # Walks: grow a range from one fixed end and find where ok (the function you fill in at the top) stops holding.
    # O(log N) calls to ok and combine.
    #
    # Both return an index, never a Node or a value:
    #   firstFailRight(l, x)  the first i >= l where ok(rangeQuery(l, i), x) is false, or n if there's none
    #   firstFailLeft(r, x)   the last i <= r where ok(rangeQuery(i, r), x) is false, or -1 if there's none
    # You get l (or r) back when ok already fails on that one element. ok holds on everything before the answer (i - 1
    # or i + 1 is the last good end; that's l - 1 or r + 1, an empty range, when you got l or r back).
    #
    # There's no counter to keep. A walk written by hand for the k-th one from l keeps one: seen = 0, skip a whole node
    # while seen + (its count) < k, then seen += (its count). The node ok gets is everything from l combined, so its
    # count already is seen plus the next piece, and ok is just:
    #     return node.cnt < x  (cnt: whatever field of your Node counts them, x: the k)
    #
    # With the example ok above:
    #   seg.firstFailRight(l, x)  the first i >= l with a[i] < x (n if none)
    #   seg.firstFailLeft(r, x)   the last i <= r with a[i] < x (-1 if none)
    # Other oks for the example Node:
    #   return node[0] <= x  (the sum so far: with every a[i] >= 0 it only grows)
    #     j = seg.firstFailRight(l, x) - 1  the longest a[l..j] with sum <= x (j = l - 1: a[l] alone is over)
    #     j = seg.firstFailLeft(r, x) + 1   the longest a[j..r] with sum <= x (j = r + 1: a[r] alone is over)
    #
    # the first i >= l where ok(rangeQuery(l, i), x) is false, or n; needs 0 <= l < n, else IndexError
    def firstFailRight(self, l, x):
        if not 0 <= l < self.n:
            raise IndexError("firstFailRight: needs 0 <= l < n")
        self._acc = None  # the Node of everything absorbed so far, a[l..]; None until the first piece
        res = self._firstFailRight(1, 0, self.n - 1, l, x)
        self._show(f"firstFailRight({l}) -> {res}")
        return res

    # the last i <= r where ok(rangeQuery(i, r), x) is false, or -1; needs 0 <= r < n, else IndexError
    def firstFailLeft(self, r, x):
        if not 0 <= r < self.n:
            raise IndexError("firstFailLeft: needs 0 <= r < n")
        self._acc = None  # the Node of everything absorbed so far, a[..r]; None until the first piece
        res = self._firstFailLeft(1, 0, self.n - 1, r, x)
        self._show(f"firstFailLeft({r}) -> {res}")
        return res

    def _firstFailRight(self, nodeI, tl, tr, l, x):
        if tr < l:
            self._trace(nodeI, tl, tr, "all of it before l: skip")
            return self.n
        if l <= tl:
            node = self.tree[nodeI]
            cand = node if self._acc is None else self.combine(self._acc, node)
            if ok(cand, x):
                self._acc = cand
                self._trace(nodeI, tl, tr, f"ok holds on {nodeStr(cand)}: absorb all of it")
                return self.n
            if tl == tr:
                self._trace(nodeI, tl, tr, f"ok fails on {nodeStr(cand)}: the answer is {tl}")
                return tl
            self._trace(nodeI, tl, tr, f"ok fails on {nodeStr(cand)}: look inside, the left half first")
        else:
            self._trace(nodeI, tl, tr, "cut by l: look inside, the left half first")
        self._pushDown(nodeI, tl, tr)
        tm = (tl + tr) // 2
        i = self._firstFailRight(2 * nodeI, tl, tm, l, x)
        return i if i < self.n else self._firstFailRight(2 * nodeI + 1, tm + 1, tr, l, x)

    def _firstFailLeft(self, nodeI, tl, tr, r, x):
        if tl > r:
            self._trace(nodeI, tl, tr, "all of it past r: skip")
            return -1
        if tr <= r:
            node = self.tree[nodeI]
            cand = node if self._acc is None else self.combine(node, self._acc)
            if ok(cand, x):
                self._acc = cand
                self._trace(nodeI, tl, tr, f"ok holds on {nodeStr(cand)}: absorb all of it")
                return -1
            if tl == tr:
                self._trace(nodeI, tl, tr, f"ok fails on {nodeStr(cand)}: the answer is {tl}")
                return tl
            self._trace(nodeI, tl, tr, f"ok fails on {nodeStr(cand)}: look inside, the right half first")
        else:
            self._trace(nodeI, tl, tr, "cut by r: look inside, the right half first")
        self._pushDown(nodeI, tl, tr)
        tm = (tl + tr) // 2
        i = self._firstFailLeft(2 * nodeI + 1, tm + 1, tr, r, x)
        return i if i >= 0 else self._firstFailLeft(2 * nodeI, tl, tm, r, x)
    # ---- end of walks ----
