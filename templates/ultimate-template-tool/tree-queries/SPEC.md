# Tree query templates: spec

The menu is `site/lib/tree-query-picker.ts`. This file says how every op on it gets a template. Built so far: the
shape templates and the node-, edge- and both-value templates (steps 1 to 3 in section 9).

## 1. Input (every template)

`Tree(edges, root, vals)`: `root` required, `vals` optional.

- `edges`: `[(a, b)]`, or `[(a, b, w)]` when edges carry a weight. An edge's weight is its value.
- Nodes are `0..n-1` or `1..n`, found from the smallest label in the edge list (from `root` when there are no edges).
- `vals[node]` is node's value: length `n` when 0-indexed, `n + 1` when 1-indexed (`vals[0]` ignored).
- Checked at build: every edge has the same length (2 or 3); `len(vals)` is the largest label + 1.
- All traversals are iterative (no recursion anywhere).

## 2. How a tree op becomes a range op

One heavy-light pass lays the nodes out in an array `pos[node]` so that:

- every heavy chain is one contiguous stretch, and
- every subtree is one contiguous stretch `[pos[node], pos[node] + size[node] - 1]`.

One range structure is built over that one array (a second one for edge values, each edge stored at its child end).

| Tree op | Becomes |
|---|---|
| one node / one edge | a point op at `pos` (an edge: at its deeper end, so `(a, b)` and `(b, a)` both work) |
| subtree of node | one range op (edge values: the same stretch without `pos[node]`) |
| path a..b | O(log n) range ops, one per chain piece (edge values: the piece holding the LCA skips the LCA) |

A generated tree file holds the range template's class, copied unchanged, then a `Tree` class that owns one and
translates calls. Complexity: subtree and one-node ops cost what the range op costs; path ops cost it times log(n).

## 3. Path ops: how the pieces combine

`a -> lca` pieces run against array order, `lca -> b` pieces run with it. That decides which range op each piece calls.

| Path op family | Per piece | Combine |
|---|---|---|
| Sum, SumMod, XOR, counts (`CountLtX`...), sums by value (`SumLtX`...), `CountOccurrences` | same range op | add (xor) |
| Min, Max, Gcd, AND, OR, nearest to x, Max/MinXorAgainstX | same range op | min / max / gcd / and / or |
| Assign, Add, Chmax, Chmin, XOR/OR/AND apply, AddMod, MultMod, AffineMod | same range update on every piece | none |
| AddArithSeq | `rangeAddArithSeq` with `+step` on with-order pieces, `-step` (from the far end) on against-order pieces | none |
| Hash, HashReversed, IsPalindrome, PathsEqual | `rangeHash` on with-order pieces, `rangeHashReversed` on against-order pieces | hash concatenation (needs each piece's length) |
| First / Last search (Gte, Gt, Lte, Lt, Eq), NearestAncestor | pieces in walking order; `leftmost...` on with-order pieces, `rightmost...` on against-order ones | first piece that answers |
| Max / Min prefix and suffix sum | `rangeSum` + `maxPrefixSum` (or `maxSuffixSum` on against-order pieces) | running sum + best |
| First prefix-sum / last suffix-sum searches | piece sum, then the range search inside the piece that crosses | running sum |
| AllEvenFrequency | random key per value, XOR over the path is 0 | xor |

## 4. What wrapping cannot do: dedicated templates

| Family | Method | Cost per op | Limits |
|---|---|---|---|
| Shape ops (no values) | heavy-light arrays: lca, kthAncestor, kthNodeOnPath, median, isOnPath, dist-to-path, path intersection, rooted-at-r forms; `countAtDepthInSubtree` by a per-depth list of positions | log(n) | none. Also a binary-lifting variant and an O(1)-lca variant (Euler tour + sparse table) to rank against |
| Path Sum / XOR, single log | Fenwick tree on the Euler tour (value at entry, minus at exit) | log(n) | one-node updates, or path/subtree add with one-node reads |
| Path Sum / XOR / Hash, no updates | prefix from the root | lca cost | static |
| Path Min / Max, no updates | sparse table over the layout | log(n) | static |
| Path KthSmallest / KthLargest, SumSmallestK, SumKth...Range, SumAbsDiffToMedian, and single-log counts / sums by value | persistent segment tree, one version per node (its root path); answer from versions a, b, lca, parent(lca) | log(U), or log(n) with values known up front | static |
| The same with one-node updates | Fenwick tree of value trees over the Euler tour | log(n)*log(U) | one-node assign / add only |
| Path MaxSubarraySum / MinSubarraySum, LongestEqualRun | heavy-light + segment tree whose merge knows direction | log^2(n) | with one-node or path assign / add |
| Path CountDistinct, AllDistinct | heavy-light + segment tree of bitsets, one bit per distinct value; a node's bitset is the OR of its children | log^2(n) * D/64 per query (D = distinct values) | memory about 2 * n * D / 8 bytes, so for up to a few thousand distinct values. Updates: one-node assign, path / subtree assign (not add). Values need not be known up front: each new value gets the next free bit, and the bitsets grow to fit (Python ints by themselves; C++ makes every bitset half as wide again when the bits run out, which copies them all: up to 2.5x the memory for a moment) |
| SubtreeAddByDepth | two coefficient arrays (`A + B * depth`) | log(n) | reads: one node, subtree sum, path sum (not min / max) |
| Subtree anything | none needed: one range op | the range op's cost | whatever the range template supports |

## 5. Node and edge values together

- A `both-` template: node values and edge weights in one `Tree`, two copies of one range structure over one layout
  (section 9, step 3). It needs one structure that covers both sides' ops.
- Where no single structure does, use a node- template and an edge- template side by side, built from the same edge
  list: node values and edge weights never affect each other.

## 6. Size

| Part | Folders |
|---|---|
| Node-value templates (one per structure type and set of tree ops) | 1,192 today (grows as more path ops are covered) |
| Edge-value templates | 1,192 today |
| Node values + edge weights in one Tree (both-) | 1,192 today |
| Dedicated (section 4) | 40 to 60 |

Each folder: `template.py` and one `template.cpp`. For scale: range queries are 14,760 folders, sets 6,734.

### One C++ file, fast by default

Range fast mode changes no logic: it marks the methods `LEETCODE_NO_SANITIZE` and makes the member vectors
`HotVector`. So a tree folder has one C++ file, built from the range folder's `fast.cpp` (from `template.cpp` for the
few range folders with no fast version), with the `Tree` class's own methods marked the same way. Its header says:

- this is fast mode: sanitizers are skipped inside the template, so a bad access in it goes unreported;
- to turn that off (when debugging with sanitizers), put `#define LEETCODE_NO_SANITIZE` above the template;
- it needs GCC or Clang.

Measured without sanitizers (g++-15 -O2, 3,000,000 mixed rangeAdd / rangeSum / rangeMin on n = 200,000, three runs
each): `template.cpp` 427 / 408 / 409 ms, `fast.cpp` 423 / 409 / 411 ms, same answers. One template, one compiler.

## 7. Generator and the dependency on range templates

- `tree-query-tests/gen_tree.py` reads each range template (its `@operations`, `@complexities`, `@memory` header and
  its class), and writes the tree folder. The tree-op -> range-op table lives in that one file.
- A range template's bug fix or speed-up: rerun `gen_tree.py`; the tree files pick it up.
- A range op renamed, or a constructor changed: update the table in `gen_tree.py`, rerun.
- Nothing fails silently: each generator's `--check` (run by `run_all_tests.sh`) fails when a tree file differs from
  what the generator makes now, and the generator stops with the op's name when a range op it needs is gone.

## 8. Tests

- Brute force: a plain parent-pointer tree that walks every path and subtree.
- Shapes: random, chain, star, caterpillar, binary, one node; both labelings; both value targets.
- Every tree op against every range structure family that backs it; all folders in the full run.
- A 100,000-node chain in Python for every shell, to prove no recursion.
- `test_tree.py --ordered`: the direction stress test. A wrong reading direction for one chain piece (in a search, a
  prefix sum, the best stretch, an arithmetic-sequence add) changes about one answer in a hundred even on trees built
  to show it, so a few folders that between them have every ordered op get 150 trials each on nested-chain trees,
  nearly every op an ordered one. After changing a generator, break it on purpose and check a test notices.

## 9. Order of work

1. Shape templates. DONE: `shape-heavy-light` (O(n) memory, log per op) and `shape-heavy-light-lca-table` (O(1) lca,
   n log n memory), written by `tree-query-tests/gen_tree_shape.py`, tested by `tree-query-tests/test_tree_shape.py`,
   on the site through `npm run gen:tree-queries`. No binary-lifting variant: heavy-light matches its cost per op with
   less memory.
2. Node-value templates. DONE: `tree-query-tests/gen_tree.py` writes `tree-queries/node-<range folder>/` (1,192 folders:
   one per structure type and set of tree ops, from the lightest range folder that gives it), tested by
   `tree-query-tests/test_tree.py` against a plain-tree brute force that reuses the range tests' op semantics.
   Every value template also has every shape op (the layout is already there; `SHAPE_OPS` in `gen_tree.py`).
   - Covered: one node (get, assign, add, chmax, chmin); every subtree update and query the range template has; on a
     path: the uniform updates, the arithmetic-sequence add, Sum / Min / Max / Gcd / XOR / AND / OR, counts and sums by
     value, nearest to x, max / min xor against x, max / min prefix and suffix sums, the prefix-sum searches, First /
     Last / NearestAncestor searches, and max / min subarray sum (each piece gives its sum, best prefix, best suffix
     and best inner stretch: four range ops a piece), and hashing: Hash, HashReversed, IsPalindrome, PathsEqual (each
     piece gives its hash, or its reversed hash when read backwards, and the pieces are joined the way the range
     structure joins two halves, hash(A then B) = hash(A) * base^len(B) + hash(B), with its own base and modulus, so a
     path's hash equals the range structure's hash of the same values).
   - Not wrapped: the by-rank ops, AllEvenFrequency, CountDistinct / AllDistinct and the longest equal run on a path
     (they need more than the range template's public answers), and SubtreeAddByDepth. Each has its own template:
     steps 4 to 8. Range folders left out: those whose constructor takes something a Tree cannot pass through
     (brackets, an update list, a stride cutoff), that split their ops over two classes, or that only have updates
     (nothing would read a value back: the range versions rely on getAll, which the tree menu does not have).
2b. Edge-value templates. DONE: the same generator with the edge target writes `tree-queries/edge-<range folder>/` (1,192
   folders, the same coverage as the node ones). `Tree(edges, root)` with `[(a, b, w)]`; each edge's weight sits at its
   lower end's position, so a path's lca piece starts one past the lca and a subtree skips its own top. One edge is
   named `(a, b)` in either order; a search returns an edge as its lower end. With no edges to look at (a path a..a,
   a leaf's subtree) a query answers its neutral value, written in its own comment (`EMPTY` in `gen_tree.py`): 0 for
   sums, counts, xor, OR and gcd; +inf / -inf (C++: the type's largest / smallest value) for min / max; None / nullopt
   for nearest-to-x; -1 for AND; True for the all-distinct / all-even checks; -1 for searches. Queries with no neutral
   value (kth smallest, sum of the k smallest, mode, sum of |weight - median|) raise.
3. Node values and edge weights together. DONE, wider than first planned: `tree-queries/both-<range folder>/`, one per
   range folder that makes a node- folder (1,192). One `Tree(edges, root, vals)`, one layout, two copies of the same
   range structure (`nodeSeg`, `edgeSeg`), every node op and every edge op that structure gives. So a mixed selection
   is covered whenever one structure can do both sides, not only for the common ops; the cost is that the two sides
   cannot have different structures (a lighter one for the side that needs less). Pairing two different structures
   would be the square of the count and would need their classes and helpers renamed apart. The picker offers a both-
   template only when both a node op and an edge op are picked.
4. Single-log path sum / xor with one-value updates. DONE: `tree-queries/path-{sum,xor}-fenwick-{node,edge}` from
   `tree-query-tests/gen_tree_fenwick.py`: each value sits at its node's position in a Fenwick tree and is taken back
   just past that node's subtree, so a prefix is a root path and a path is two prefixes minus the part above the lca.
   Get / assign / add / chmax / chmin on one node or edge, path sum (or xor), subtree sum (or xor), all O(log n).
   The `path-even-fenwick-*` pair is the xor one over random keys (a key per distinct value, an even number of equal
   values xors to 0): PathAllEvenFrequency and SubtreeAllEvenFrequency, with the same one-value updates.
   Not yet: the static prefix-from-root and sparse-table versions, and path add with one-node reads.
5. By-rank on a path. DONE for fixed values: `tree-queries/path-rank-node` and `path-rank-edge`, written by
   `tree-query-tests/gen_tree_rank.py` (a persistent seg tree with a version per node: its path from the root; a path is
   `ver[a] + ver[b] - ver[lca] - ver[parent(lca)]`, for edges `ver[a] + ver[b] - 2 * ver[lca]`). Kth smallest / largest,
   sum of the k smallest / largest, sum of a rank range, sum of |value - median|, and in one log the counts and sums by
   value, nearest to x, sum, min, max. The same with updates: step 9.
6. Count distinct on a path. DONE: `tree-queries/path-distinct-bitset-node` and `path-distinct-bitset-edge`, written
   by `tree-query-tests/gen_tree_bitset.py`: a segment tree over the positions whose nodes each hold a bitset, one bit
   per distinct value under the node (a parent is the OR of its children). A path ORs the O(log n) nodes of each of
   its O(log n) chain pieces and counts the bits: O(log^2 n * D / 64) for D distinct values, 2 * n * D / 8 bytes, so
   for up to a few thousand distinct values. PathCountDistinct / PathAllDistinct, the same two on a subtree
   (O(log n * D / 64)), get / assign / add / chmax / chmin on one node or edge, and PathAssign / SubtreeAssign (lazy:
   a tree node's tag is the bit everything under it became; no path add, which would move every value to a new bit).
   A value gets its bit the first time it appears, and the bitsets grow to fit: Python ints by themselves, and C++
   makes every bitset half as wide again (at least one word) when a new value finds every bit taken. There is no cap
   argument (there was a C++ `distinctCap` until 2026-11-13; the user asked for bitsets that grow instead). One
   widening copies every bitset, O(n * D / 64); all of them together cost less than five builds, so the ops that can
   bring a new value are marked amortized. A bit is never handed back, so D counts every value that ever appeared.
   The site ranks the new cost factor `D/64` as 16 words. Measured in C++: 200,000 nodes, 1,000 distinct values,
   100,000 mixed path assigns and path counts in about 0.1 s when the values are all there at the start (75 MB), and
   about the same when the tree starts as all zeros and the 1,000 values arrive through assigns (7 widenings), but
   then the peak is 200 MB on this Mac: the old and the new bitsets exist side by side while one widening runs.
7. Longest equal run on a path. DONE: `tree-queries/path-run-node` and `path-run-edge`, written by
   `tree-query-tests/gen_tree_run.py`. Wrapping cannot give it: a chain piece must also say how it starts and ends
   (its first and last value and how many equal values it starts and ends with), which `longestEqualRun` does not, and
   reading that out of each range structure's internals would tie the tree files to them. So: its own segment tree
   over the positions, a node holding (first, last, run at the start, run at the end, longest run, size); two
   summaries join in O(1) and a piece read backwards is the same numbers swapped. PathLongestEqualRun in O(log^2 n),
   with lazy PathAssign / PathAdd / SubtreeAssign / SubtreeAdd (an assign makes a node one run, an add moves its two
   end values) and get / assign / add / chmax / chmin on one node or edge. To mix it with other queries, keep a
   second Tree beside it. Measured in C++: 200,000 nodes, 200,000 mixed path updates and queries in 0.3 to 1 s.
8. SubtreeAddByDepth. DONE: `tree-queries/subtree-depth-add-fenwick-{node,edge}` and
   `subtree-depth-add-mod-fenwick-{node,edge}` (type `euler-fenwick`), written by `tree-query-tests/gen_tree_depth.py`.
   `test_tree.py` now also takes folders that start with `subtree-`, and `Sim.run` holds the brute force for the new
   update. Measured in C++: 200,000 nodes, 400,000 mixed updates and sums in 0.2 s (0.4 s with MOD).
   Everything O(log n), on five Fenwick trees over the positions:
   - An update adds `A + B * depth(u)` to every u in a stretch of positions `l..r` whose top is at depth `e`. Node
     template: `l = pos[x]`, `e = depth(x)`; edge template: `l = pos[x] + 1`, `e = depth(x) + 1` (an edge is kept at
     its lower end, so its k is `depth(lower end) - depth(x) - 1`). `SubtreeAddByDepth(x, start, step)` is
     `A = start - step * e`, `B = step`; `SubtreeAdd(x, c)` is `A = c`, `B = 0`.
   - `ca`, `cb`: difference trees, so a prefix sum is the A (the B) that applies at a position.
   - `sa`, `sb`: their partners for sums over positions: `sa` gets `A * l` at `l` and `-A * (r + 1)` at `r + 1`; `sb`
     gets `B * depSum[l]` and `-B * depSum[r + 1]` (`depSum[i]` = the depths at positions < i, summed). Then the
     sum of the values at positions <= k is
     `first[k + 1] + (k + 1) * ca(k) - sa(k) + depSum[k + 1] * cb(k) - sb(k)`. An add to one value alone goes into
     `base[v]` and into `sa` as `-x` at its position.
   - `up`: a difference tree for sums along the path from the root. With `tri(d) = d * (d + 1) / 2`, an update adds
     `A * (1 - e) - B * tri(e - 1)` on `l..r`, and an add of x to one value adds x on that node's whole subtree. Then
     `S(v) = rootSum[v] + up(p) + ca(p) * depth(v) + cb(p) * tri(depth(v))` is the sum on the path root..v, and a path
     sum is `S(a) + S(b) - S(lca) - S(parent(lca))` (edges: `S(a) + S(b) - 2 * S(lca)`).
   - One value: `base[v] + ca(p) + cb(p) * depth(v)`.
   - C++: intermediate products can pass 64 bits though the answer fits (A is about `-step * depth`), so the plain
     version computes in `unsigned long long` (wraps, exact mod 2^64) and the MOD version in `__int128` residues.
   - Ops: get / assign / add on one node or edge (plus chmax / chmin without MOD), SubtreeAdd, SubtreeAddByDepth,
     SubtreeSum, PathSum (the MOD folders: SubtreeAddMod, SubtreeAddByDepthMod, SubtreeSumMod, PathSumMod; values kept
     in [0, MOD)). No path updates: a path add would break the sums from the root that make the path sum one log.
9. By-rank on a path with one-value updates. DONE: `tree-queries/path-rank-updates-node` and `path-rank-updates-edge`,
   written by `tree-query-tests/gen_tree_rank_updates.py` (the public path ops are `gen_tree_rank.py`'s, over a list
   of trees instead of three or four versions). The starting values stay in the persistent tree (a version per node);
   changes go into a Fenwick tree over the positions whose nodes are value trees from the same node pool: changing v
   from old to new counts old one time less and new one time more from `pos[v]` on, and the opposite just past v's
   subtree, so the Fenwick trees through `pos[u]` correct the path root..u. A query walks the value range once over
   the 4 versions plus the 4 * O(log n) Fenwick trees: O(log n * log U). Values are not known up front, so the value
   range comes from `valLo` / `valHi` constructor arguments, as in the range templates (U is its size).
   Every by-rank and by-value path query of the fixed-value templates, plus get / assign / add / chmax / chmin on one
   node or edge.
   Memory is the catch, and the template says so with numbers. Measured in C++ at n = 2 * 10^5, U = 10^9: 124 MB to
   start, then about 500 new tree nodes (10 KB) an update, never freed, so 10^4 updates add 100 MB. Time is no issue
   (10^4 updates in 0.07 s, 2 * 10^4 queries in 0.02 s). An alternative with small memory (a value tree whose nodes
   hold ordered sets of positions) costs another log per query and much more code; not planned.
10. Static path templates. DONE, as far as they add anything to wrapping:
   - Path min / max / gcd / AND / OR with no updates are already O(log n) through the wrapped sparse-table folders
     (`node-pointGet-rangeMin`, ...), and path sum through the wrapped prefix-sum folder (`node-rangeSum`). A sparse
     table over the layout would cost the same log, so there is no dedicated template for those.
   - Fixed values with O(1) queries: `tree-queries/path-static-node` and `path-static-edge` (type `root-prefix`),
     written by `tree-query-tests/gen_tree_static.py`. Sums, xors and hashes from the root are prefix arrays, a path
     is two or three reads of them around the lca, and the lca is O(1) with the shape template's table (n log n
     memory; `gen_tree_shape.py`'s `py_layout_body(table=True)` ... hand that variant out). PathSum, PathXOR, PathHash
     / HashReversed / IsPalindrome / PathsEqual, SubtreeSum, SubtreeXOR and get, all O(1).
     Hash of a path read a -> b: `down[v]` is the hash of root..v read downwards and `up[v]` the sum of
     hash(value) * base^depth along root..v. The way up to the lca is a difference of two `up` values times an inverse
     power of the base (precomputed); the way down is `down[b] - down[lca] * base^len`. Its base is its own, so its
     hashes do not equal a range structure's.
     Measured in C++: 200,000 nodes built in 11 ms, 2 million sum + xor + hash queries in 0.05 s.

Section 9 has nothing left to do.

## 10. Decided

1. `PathMult` / `PathAffine` exist only with MOD (`...MultMod`, `...AffineMod`): the range side has no version
   without it. Add, AddArithSeq, AddByDepth and Sum keep the "with fixed MOD" checkbox.
2. Not on the menu: path Mode and path Mex (offline only: Mo's algorithm on the tree, every query up front), and Kth
   match. Subtree Mode and Mex stay (one range query).
3. Path CountDistinct / AllDistinct stay, on bitsets (section 4).

## 11. Generic tree templates (fill-ins)

Asked for on 2026-11-13: templates like the generic seg trees (`generic-seg-trees/`), where you write what a stretch of
values is summed up as and how two stretches join, for node values, edge weights, or both, with lazy updates and
order-sensitive paths as extras you only fill in when you pick them. No identity values anywhere.

Decided with the user:

1. **Three kinds, each plain or lazy** (six families, in `generic-trees/`): `GenericTreeNodes`, `GenericTreeEdges`,
   `GenericTreeBoth`, and `GenericLazyTree...` for each. Both = node values and edge weights in one Tree with two
   separate merges: `nodePathQuery` and `edgePathQuery` answer on their own and never see each other.
2. **What you fill in**, named after what the user called them ("node data", "edge data"):
   `NodeVal` (a node's raw value), `NodeData` (what a stretch of nodes is summed up as), `nodeLeaf(v, node)`,
   `nodeCombine(left, right)`; lazy adds `NodeTag`, `nodeApply(data, tag)`, `nodeCompose(old, newer)`. Edges: the same
   with `Edge...` / `edge...`, and `edgeLeaf(w, a, b)` gets the edge's two ends (a the upper one).
3. **Order-sensitive paths: the user writes `nodeReverse(data)` / `edgeReverse(data)`** (as in the generic treaps),
   only in the version for it. The default version has no reverse to fill in (`.norev` files, as the treaps name
   them); a checkbox on the site switches to the one with reverse. The alternative (the template keeps both
   directions itself, nothing to write, twice the memory) was offered and turned down.
4. **No identity values**: the seg tree marks slots that cover nothing (as the generic seg trees do), a path's pieces
   are joined starting from the first one, and a pending tag slot is marked empty. A node path or subtree always has a
   node. **An edge query with no edges (the path a..a, a leaf's subtree) raises** IndexError / out_of_range (the
   user's choice over returning None / nullopt); an edge update there does nothing.
5. `Tree(edges, root, vals)` as everywhere: the functions are the ones written above the class, not constructor
   arguments (the Python generic seg trees pass them in; here the agreed constructor wins).
6. C++ comes in the three example levels of the generic seg trees (`.simple.cpp`, `.cpp`, `.complex.cpp`), one
   version each, in fast mode like every tree template. Fast mode covers the functions filled in: each starts with
   `LEETCODE_NO_SANITIZE`, as in the generic seg trees' fast version (the file's fill-in note and the site drawer both
   say so, with the one-line off switch). At first they kept their sanitizers; the user asked whether that was
   documented and wants no hidden slowdown, and an unmarked function cannot be inlined into the marked tree code.

Turned down (2026-11-13): a seventh kind, **one merge that sees nodes and edges together** (`leaf(nodeVal)` and
`combine(left, edgeWeight, right)`, so a path is folded node, edge, node, ... in order). The user has no use for it:
two separate merges are fine as long as they cost nothing extra. Measured in C++ (200,000 nodes, 300,000 mixed node
path updates, assigns and path queries): 131 to 144 ms in the nodes-only template and the same in the both template,
whose build takes 10 ms instead of 8 and whose memory is the two seg trees' together.

Generator: `tree-query-tests/gen_tree_generic.py`; tests: `tree-query-tests/test_tree_generic.py` (every commented
example switched on, against a plain fold over the path, in both languages).

**Built (2026-11-13):** the six families, 48 files (per family: 2 Python, 6 C++), all passing; the tests also check
what the leaf functions are handed (a node's own label; an edge's two ends, the upper one first). On the site they are
the tree picker's "Generic tree templates" menu (`site/lib/generic-tree-templates.ts`), copied to
`public/tree-query-templates/_generic/` by `npm run gen:tree-queries`; the drawer's "order matters on a path" checkbox
switches from the `.norev` file to the one with reverse. Deliberate bugs: 140 caught. The ones not caught cannot change
an answer: joining in the wrong order in a `.norev` file (its examples do not depend on order), composing two add tags
in the wrong order (adds commute; the complex example, assign then shift, catches it), and not copying a slot whose
right child is all padding (such a slot is never read).

## 12. Single-log path updates (2026-11-13)

The user's rule: no O(log^2 n) where O(log n) exists. An audit of every update / query pairing found three still at
log^2: path add with one-value reads, path xor with one-value reads, path add with subtree sums. Built as
`path-add-fenwick-{node,edge}`, `path-add-mod-fenwick-{node,edge}` and `path-xor-apply-fenwick-{node,edge}`
(`tree-query-tests/gen_tree_path_add.py`), every op O(log n):

- A path update leaves marks instead of touching the path: +x at both ends, -x at the lca and at the node above it
  (edges, kept at their lower end: +x at both ends, -2x at the lca; xor: x at each of those, and for edges at the two
  ends only). A value is its starting value plus every mark inside its subtree, one Fenwick range sum.
- A subtree's sum counts a mark at y once per node between y and the top, so a second tree keeps mark * depth (xor:
  the marks are kept by depth parity). Subtree adds are kept apart as "add over a stretch of positions" (two more
  trees; xor: by position parity). One value changes through a mark at it, taken back at its parent.
- Ops: Get, Assign, Add, Chmax, Chmin, PathAdd / PathXORApply, SubtreeAdd / SubtreeXORApply, SubtreeSum /
  SubtreeXOR (the MOD folders: Get, Assign, Add, PathAddMod, SubtreeAddMod, SubtreeSumMod).
- Not possible in one log, so not here: a path update together with a path query (path add + path sum), and path
  queries that cannot be taken back (min / max / gcd) once there are updates. Those stay O(log^2 n) through the
  wrapped heavy-light templates; only a link-cut tree would change that.

Measured in C++ (200,000 nodes, 400,000 ops: path add, then a value and a subtree sum), against the wrapped BIT
template that was the best before: 0.33 to 0.43 s against 1.0 to 1.1 s on a balanced binary tree, 0.31 s against
0.57 to 0.64 s on a random tree, and 0.16 to 0.22 s against 0.12 s on a nearly straight chain (few chains to cross,
so log^2 is not felt there and the eight Fenwick updates of a path add cost more).

Deliberate bugs: 106 planted, all caught but "a Fenwick entry is not reduced" in the Python MOD files, which cannot
change an answer there (Python ints do not overflow); in C++ it is caught by a fixed check with a modulus near 2^62.

A second audit (every pairing of no / one-value / subtree / path updates with get, path and subtree sum, xor, min and
max) found one more: subtree xor with a path xor query. Built as `subtree-xor-apply-fenwick-{node,edge}`
(`gen_tree_subtree_xor.py`): a subtree xor shows in root..v when v's depth has the parity of the subtree's top, so the
update goes to one of two trees by that parity. 32 deliberate bugs, all caught. What is left at O(log^2 n) after it:
any path update with a path query; path min / max with any update; path assign with anything; and a sum under xor
updates (or a min / max under them), which the range side only has per bit or by sqrt.

A third audit (2026-11-14, every node update against every query that can be taken back: sum, xor, even frequency,
hash) found path hashing: with one-value updates it went through the wrapped templates at O(log^2 n). Built as
`path-hash-fenwick-{node,edge}` (`tree-query-tests/gen_tree_hash_fenwick.py`), every op O(log n):

- `path-static-*`'s two sums along root..v (hash * base^depth, and hash / base^depth), kept in two Fenwick trees read
  by prefixes instead of prefix arrays: a term sits at its node's position and is taken back just past the subtree.
- SubtreeAdd too: each sum grows by a geometric sum of powers of the base. The part that depends on the subtree's top
  goes into the trees like a value; the part that depends on the node's own depth is (the total added to that node,
  a third Fenwick tree) * 1 / (B - 1) * a power, worked out at read time.
- Ops: Get, Assign, Add, Chmax, Chmin, SubtreeAdd, PathSum, PathHash, PathHashReversed, PathIsPalindrome,
  PathsEqual. No subtree assign, no path updates.
- PathSum (added 2026-11-29) is a fourth Fenwick tree, `tot`: the plain value along root..v. A subtree add of x with
  its shallowest changed value at depth `top` gives a value at depth d the sum x * (d + 1 - top): -x * top goes into
  `tot` over the subtree, and (the total added) * (d + 1) is worked out at read time. 12 deliberate bugs, 12 caught.
- 18 deliberate bugs, 17 caught; the one left ("an edge template does not skip the root in the build") cannot change
  an answer: a term at the root is in every sum and drops out of every hash.
- Measured in C++ (200,000 nodes, 400,000 ops: one-value add, then a path hash) against the wrapped
  `node-seg-tree-min-max-hash` (the lightest wrapped template with a hash; it also keeps min and max): 0.04 to
  0.06 s against 0.07 to 0.08 s on a balanced binary tree, 0.035 s against 0.06 s on a random tree, 0.03 s against
  0.08 s on a nearly straight chain.

The path add of an arithmetic sequence with one-value reads or subtree sums, left open by that audit, was built
2026-11-14 as `path-add-arith-fenwick-{node,edge}` and `path-add-arith-mod-fenwick-{node,edge}` (the "arith" modes of
`gen_tree_path_add.py`): the plain path-add templates plus `PathAddArithSeq` / `PathAddArithSeqMod`, every op
O(log n). The plain folders stay as they are (four trees, not six), and the picker still prefers them when no
arithmetic sequence is asked for.

- Walking a -> b, the term is a straight line in the depth on each side of the lca: going up from a it is
  (start + step * depth(a)) - step * depth, going down to b it is start + step * (depth(a) - 2 * depth(lca)) +
  step * depth (edges: one less in the bracket). The constants are ordinary marks.
- The "times depth" parts are slopes: a slope of k at y gives every node from y up to the root k * (its own depth).
  Tree s1 keeps the slopes (a value reads the slopes inside its subtree times its depth), s2 keeps slope *
  (1 + ... + depth), since a subtree's sum sees depth(top) + ... + depth(y) of a slope at y.
- 23 deliberate bugs, 21 caught; the two left drop a "reduce mod MOD" in the C++ MOD files where the Fenwick add
  reduces anyway and nothing can pass 128 bits. A fixed check with a modulus near 2^62 is in `test_tree.py`.
- Measured in C++ (200,000 nodes, 400,000 ops: an arithmetic-sequence path add, then a value and a subtree sum)
  against the wrapped BIT template (`node-...-rangeAdd-rangeAddArithSeq-rangeSum`), same answers from both: 0.08 to
  0.09 s against 0.26 s on a balanced binary tree, 0.08 s against 0.14 s on a random tree, 0.07 s against 0.10 s on
  a nearly straight chain.

Still open: multiplying mod a prime (turned down, 2026-11-13).

The link-cut tree (the only way to one log for a path update with a path query, path min / max under updates, or a
path assign) was measured 2026-11-29 and not built: the rule was "add it if it is faster", and it is not. A plain
splay link-cut tree in C++ against the wrapped heavy-light templates, same answers from both, N nodes and N update +
query pairs, seconds (link-cut / heavy-light):

    N = 200,000              balanced binary   random        nearly a chain   chain
    path add + path sum      0.35 / 0.31       0.24 / 0.16   0.33 / 0.11      0.36 / 0.02
    assign one + path max    0.33 / 0.06       0.22 / 0.04   0.28 / 0.04      0.28 / 0.02
    path assign + path sum   0.35 / 0.24       0.38 / 0.15   0.34 / 0.16      0.42 / 0.06

At N = 1,000,000 on the balanced binary tree (the worst shape for heavy-light): 2.9 / 3.1, 2.3 / 0.45, 2.4 / 2.0.
One near tie in the worst case, slower everywhere else, up to 20 times on a chain. So these combinations stay at
O(log^2 n) on purpose.
