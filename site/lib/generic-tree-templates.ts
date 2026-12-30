import type { FillIn } from "@/components/TemplatePicker";

// The generic tree templates you fill in yourself (templates/ultimate-template-tool/generic-trees/, written by
// tree-query-tests/gen_tree_generic.py): the tree query picker's "Generic tree templates" menu lists them. You write what
// a stretch of values is summed up as and how two stretches join; there are no identity values to give.
const GITHUB = "https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/generic-trees/";
const REVERSE = {
  reverseToggle: true,
  reverseLabel: "order matters on a path",
  reverseTitle:
    "Tick this when reading a path a -> b gives a different answer than b -> a (max subarray sum, hashing, ...): the template then also needs nodeReverse / edgeReverse, the data of a stretch read backwards",
  reverseKey: "treeQueryPicker.genericWithReverse",
} as const;
// (the C++ files are in fast mode, like every tree template, and that covers the functions filled in)
const CPP_NOTE =
  "C++ is in fast mode: sanitizers are skipped in the tree and in the functions you fill in (each starts with LEETCODE_NO_SANITIZE), so a bad access in them goes unreported on LeetCode. To debug with sanitizers, put #define LEETCODE_NO_SANITIZE above the template. A helper your functions call, or a constructor of your data or tag struct, needs LEETCODE_NO_SANITIZE too to stay fast.";
const EDGE_NOTE =
  "An edge is named by its two ends in either order. An edge query with no edges (the path a..a, the edges below a leaf) raises, since there is no identity value to return; an edge update there does nothing.";

const nodeOps = (lazy: boolean): [string, string][] => [
  ["nodeGet(node)", lazy ? "log(N)" : "1"],
  ["nodeAssign(node, val)", "log(N)"],
  ...(lazy ? ([["nodeUpdate(node, tag)", "log(N)"]] as [string, string][]) : []),
  ["nodePathQuery(a, b)", "log^2(N)"],
  ...(lazy ? ([["nodePathUpdate(a, b, tag)", "log^2(N)"]] as [string, string][]) : []),
  ["nodeSubtreeQuery(node)", "log(N)"],
  ...(lazy ? ([["nodeSubtreeUpdate(node, tag)", "log(N)"]] as [string, string][]) : []),
];
const edgeOps = (lazy: boolean): [string, string][] => [
  ["edgeGet(a, b)", lazy ? "log(N)" : "1"],
  ["edgeAssign(a, b, w)", "log(N)"],
  ...(lazy ? ([["edgeUpdate(a, b, tag)", "log(N)"]] as [string, string][]) : []),
  ["edgePathQuery(a, b)", "log^2(N)"],
  ...(lazy ? ([["edgePathUpdate(a, b, tag)", "log^2(N)"]] as [string, string][]) : []),
  ["edgeSubtreeQuery(node)", "log(N)"],
  ...(lazy ? ([["edgeSubtreeUpdate(node, tag)", "log(N)"]] as [string, string][]) : []),
];
const BUILD: [string, string] = ["build", "N"];
// the first-fail walks (behind the walks checkbox): grow a path from a fixed start and find where ok stops holding
const nodeWalks: [string, string][] = [["nodeFirstFailOnPath(a, b, x)", "log^2(N)"], ["nodeFirstFailUp(node, x)", "log^2(N)"]];
const edgeWalks: [string, string][] = [["edgeFirstFailOnPath(a, b, x)", "log^2(N)"], ["edgeFirstFailUp(node, x)", "log^2(N)"]];
const WALKS_TITLE =
  "Walks: FirstFailOnPath(a, b, x) / FirstFailUp(node, x), the first node (or edge) walking from a where ok(the combined data of the path so far, x) turns false. You fill in ok at the top, like combine";

// shapeOps: every tree shape op the Tree also has (lca, kthAncestor, ...), as [signature, cost], listed under the value ops
const family = (kind: "Nodes" | "Edges" | "Both", lazy: boolean, shapeOps: [string, string][]): FillIn => {
  const what = { Nodes: "node values", Edges: "edge weights", Both: "node values + edge weights" }[kind];
  const fill = {
    Nodes: "NodeData, nodeLeaf(v, node) and nodeCombine",
    Edges: "EdgeData, edgeLeaf(w, a, b) and edgeCombine",
    Both: "NodeData / EdgeData, nodeLeaf / edgeLeaf and nodeCombine / edgeCombine (two separate merges: node queries and edge queries never see each other)",
  }[kind];
  const tags = { Nodes: "a NodeTag, nodeApply and nodeCompose", Edges: "an EdgeTag, edgeApply and edgeCompose", Both: "a tag, apply and compose for each" }[kind];
  return {
    label: `Generic ${lazy ? "lazy " : ""}tree: ${what}`,
    title: lazy
      ? `Fill in ${fill}, plus ${tags}: a tag applied to one, to a path or to a subtree`
      : `Fill in ${fill}: get, assign, path query, subtree query`,
    folder: "_generic",
    file: `Generic${lazy ? "Lazy" : ""}Tree${kind}`,
    cppLevels: true,
    ...REVERSE,
    walks: [...(kind === "Edges" ? [] : nodeWalks), ...(kind === "Nodes" ? [] : edgeWalks)],
    walksTitle: WALKS_TITLE,
    ops: [
      ...(kind === "Edges" ? [] : ([["Node values", ""], ...nodeOps(lazy)] as [string, string][])),
      ...(kind === "Nodes" ? [] : ([["Edge weights", ""], ...edgeOps(lazy)] as [string, string][])),
      BUILD,
      ["Tree shape (no values)", ""],
      ...shapeOps,
    ],
    note: kind === "Nodes" ? undefined : EDGE_NOTE,
    cppNote: CPP_NOTE,
    githubUrl: GITHUB,
  };
};

// The lift-table versions (GenericLiftTree*): no updates, but path queries and the walks in log(N), from 2^k blocks
// above each node. The walks sit behind the same checkbox as in the heavy-light ones; there is no subtree query.
const liftFamily = (kind: "Nodes" | "Edges" | "Both", shapeOps: [string, string][]): FillIn => {
  const what = { Nodes: "node values", Edges: "edge weights", Both: "node values + edge weights" }[kind];
  const fill = {
    Nodes: "NodeData, nodeLeaf(v, node) and nodeCombine",
    Edges: "EdgeData, edgeLeaf(w, a, b) and edgeCombine",
    Both: "NodeData / EdgeData, nodeLeaf / edgeLeaf and nodeCombine / edgeCombine",
  }[kind];
  const ops = (t: "node" | "edge"): [string, string][] => [
    [t === "node" ? "nodeGet(node)" : "edgeGet(a, b)", "1"],
    [`${t}PathQuery(a, b)`, "log(N)"],
  ];
  const walks = (t: "node" | "edge"): [string, string][] => [
    [`${t}FirstFailOnPath(a, b, x)`, "log(N)"],
    [`${t}FirstFailUp(node, x)`, "log(N)"],
  ];
  return {
    label: `Generic lift-table tree: ${what}`,
    title: `Fill in ${fill}: path queries (and first-fail walks) in log(N), but no updates (the values are fixed at the build)`,
    folder: "_generic",
    file: `GenericLiftTree${kind}`,
    cppLevels: true,
    ...REVERSE,
    reverseTitle:
      "Tick this when reading a path a -> b gives a different answer than b -> a (max subarray sum, hashing, ...): the template then also keeps every block read downward, so it needs no reverse function but twice the tables",
    walks: [...(kind === "Edges" ? [] : walks("node")), ...(kind === "Nodes" ? [] : walks("edge"))],
    walksTitle: WALKS_TITLE,
    ops: [
      ...(kind === "Edges" ? [] : ([["Node values", ""], ...ops("node")] as [string, string][])),
      ...(kind === "Nodes" ? [] : ([["Edge weights", ""], ...ops("edge")] as [string, string][])),
      ["build", "N log(N)"],
      ["Tree shape (no values)", ""],
      ...shapeOps,
    ],
    note: kind === "Nodes" ? undefined : "An edge is named by its two ends in either order. An edge path query with no edges (the path a..a) raises, since there is no identity value to return.",
    cppNote: CPP_NOTE,
    githubUrl: GITHUB,
  };
};

export const genericTreeTemplates = (shapeOps: [string, string][]): FillIn[] => [
  family("Nodes", false, shapeOps),
  family("Nodes", true, shapeOps),
  family("Edges", false, shapeOps),
  family("Edges", true, shapeOps),
  family("Both", false, shapeOps),
  family("Both", true, shapeOps),
  liftFamily("Nodes", shapeOps),
  liftFamily("Edges", shapeOps),
  liftFamily("Both", shapeOps),
];
