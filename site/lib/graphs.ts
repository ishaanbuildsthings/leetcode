import type { FillIn } from "@/components/TemplatePicker";
import { GRAPH_USAGE } from "@/lib/generated/graph-usage";
import { FUNCTIONAL_GRAPH_USAGE, FUNCTIONAL_GRAPH_USAGE_ONE_INDEXED } from "@/lib/generated/functional-graph-usage";

// The graph templates (templates/ultimate-template-tool/graphs/): one function each, on the Graphs tab.
const GITHUB = "https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/graphs/";

export const EULER: FillIn[] = [
  {
    label: "Euler circuit, directed O(V + E)",
    title: "A walk over an [a, b] edge list (a -> b) using every edge once and ending where it started, or None / {} if there isn't one. Optional start; labels 0..n-1 or 1..n",
    folder: "_graphs",
    file: "eulerCircuitDirected",
    usage: GRAPH_USAGE["eulerCircuitDirected"],
    ops: [["eulerCircuitDirected(edges, start?) -> [node, ...] (len(edges) + 1, first == last), or None", "V+E"]],
    githubUrl: GITHUB,
  },
  {
    label: "Euler path, directed O(V + E)",
    title: "A walk over an [a, b] edge list (a -> b) using every edge once, or None / {} if there isn't one. Optional start and end, picked from the degrees if left out; a circuit counts. Labels 0..n-1 or 1..n",
    folder: "_graphs",
    file: "eulerPathDirected",
    usage: GRAPH_USAGE["eulerPathDirected"],
    ops: [["eulerPathDirected(edges, start?, end?) -> [node, ...] (len(edges) + 1), or None", "V+E"]],
    githubUrl: GITHUB,
  },
  {
    label: "Euler circuit, undirected O(V + E)",
    title: "A walk over an undirected [node1, node2] edge list using every edge once and ending where it started, or None / {} if there isn't one. Optional start; labels 0..n-1 or 1..n",
    folder: "_graphs",
    file: "eulerCircuitUndirected",
    usage: GRAPH_USAGE["eulerCircuitUndirected"],
    ops: [["eulerCircuitUndirected(edges, start?) -> [node, ...] (len(edges) + 1, first == last), or None", "V+E"]],
    githubUrl: GITHUB,
  },
  {
    label: "Euler path, undirected O(V + E)",
    title: "A walk over an undirected [node1, node2] edge list using every edge once, or None / {} if there isn't one. Optional start and end, picked from the odd-degree nodes if left out; a circuit counts. Labels 0..n-1 or 1..n",
    folder: "_graphs",
    file: "eulerPathUndirected",
    usage: GRAPH_USAGE["eulerPathUndirected"],
    ops: [["eulerPathUndirected(edges, start?, end?) -> [node, ...] (len(edges) + 1), or None", "V+E"]],
    githubUrl: GITHUB,
  },
];

// Strongly connected components (scc.*)
export const SCC: FillIn[] = [
  {
    label: "Strongly connected components O(V + E)",
    title: "Directed [a, b] edge list (a -> b), plus numNodes and whether labels start at 1 (both required: a node with no edges never shows up in the edge list but is still its own component). Returns each node's component, each component's nodes, and the condensation DAG, ids in reverse topological order",
    folder: "_graphs",
    file: "scc",
    usage: GRAPH_USAGE["scc"],
    ops: [
      ["buildScc(edges, numNodes, oneIndexed: bool) -> scc", "V+E"],
      ["scc.numComponents -> how many components", "1"],
      ["scc.nodeToComponentId[node] -> its component id", "1"],
      ["scc.componentNodes[compId] -> its nodes, increasing", "1"],
      ["scc.componentAdj[compId] -> components it has edges to (acyclic)", "1"],
    ],
    githubUrl: GITHUB,
  },
];

// Dijkstra (dijkstraDirected.* / dijkstraUndirected.*)
const dijkstra = (kind: "Directed" | "Undirected"): FillIn => ({
  label: `Dijkstra, ${kind.toLowerCase()} O((V + E) log E)`,
  title: `Shortest distances from a source over a weighted ${kind === "Directed" ? "[from, to, weight] edge list (from -> to" : "[node1, node2, weight] edge list (both ways"}, weight >= 0), plus the previous node on a shortest path. numNodes and oneIndexed are required: a node with no edges never shows up in the edge list`,
  folder: "_graphs",
  file: `dijkstra${kind}`,
  usage: GRAPH_USAGE[`dijkstra${kind}`],
  ops: [
    [`dijkstra${kind}(edges, numNodes, oneIndexed: bool, source) -> (dist, prev)`, "V*log(E)+E*log(E)"],
    ["dist[node] -> shortest distance from source to node. None (C++: -1) if node can't be reached. With oneIndexed, dist[0] is an unused placeholder", "1"],
    ["prev[node] -> only for tracing the route itself: the node one step before node on a shortest route. None (C++: -1) for the source and unreachable nodes; prev[0] unused with oneIndexed", "1"],
  ],
  githubUrl: GITHUB,
});
export const DIJKSTRA: FillIn[] = [dijkstra("Directed"), dijkstra("Undirected")];

// BFS and 0-1 BFS (bfsDirected.* / bfsUndirected.* / zeroOneBfsDirected.* / zeroOneBfsUndirected.*): Dijkstra's call and returns
const bfs = (kind: "Directed" | "Undirected", zeroOne: boolean): FillIn => {
  const fn = `${zeroOne ? "zeroOneBfs" : "bfs"}${kind}`;
  const edgeText = zeroOne
    ? `weighted ${kind === "Directed" ? "[from, to, weight] edge list (from -> to" : "[node1, node2, weight] edge list (both ways"}, every weight 0 or 1; anything else is an error)`
    : `${kind === "Directed" ? "[from, to] edge list (from -> to)" : "[node1, node2] edge list (both ways)"}, each edge one step`;
  return {
    label: `${zeroOne ? "0-1 BFS" : "BFS"}, ${kind.toLowerCase()} O(V + E)`,
    title: `${zeroOne ? "Cheapest total weight" : "Fewest edges"} from a source over a ${edgeText}, plus the previous node on a shortest path. numNodes and oneIndexed are required: a node with no edges never shows up in the edge list`,
    folder: "_graphs",
    file: fn,
    usage: GRAPH_USAGE[fn],
    ops: [
      [`${fn}(edges, numNodes, oneIndexed: bool, source) -> (dist, prev)`, "V+E"],
      [`dist[node] -> ${zeroOne ? "cheapest total weight" : "fewest edges"} from source to node. None (C++: -1) if node can't be reached. With oneIndexed, dist[0] is an unused placeholder`, "1"],
      ["prev[node] -> only for tracing the route itself: the node one step before node on a shortest route. None (C++: -1) for the source and unreachable nodes; prev[0] unused with oneIndexed", "1"],
    ],
    githubUrl: GITHUB,
  };
};
export const BFS: FillIn[] = [bfs("Directed", false), bfs("Undirected", false)];
export const ZERO_ONE_BFS: FillIn[] = [bfs("Directed", true), bfs("Undirected", true)];

// Topological sort / DAG check (topoSort.*)
export const TOPO_SORT: FillIn[] = [
  {
    label: "Topological sort + DAG check O(V + E)",
    title: "Directed [a, b] edge list (a -> b, a must come before b), plus numNodes and whether labels start at 1 (both required: a node with no edges still has to be in the order). Returns None (C++: {}) if there's a cycle, else every node once with a before b for every edge a -> b: nodes with no incoming edges first",
    folder: "_graphs",
    file: "topoSort",
    usage: GRAPH_USAGE["topoSort"],
    ops: [
      ["topoSort(edges, numNodes, oneIndexed: bool) -> [node, ...] sources first, or None if not a DAG (C++: {})", "V+E"],
    ],
    githubUrl: GITHUB,
  },
];

// Floyd-Warshall (floydWarshallDirected.* / floydWarshallUndirected.*, each with a .oneIndexed twin behind the checkbox)
const floydWarshall = (kind: "Directed" | "Undirected"): FillIn => {
  const fn = `floydWarshall${kind}`;
  const edgeWord = kind === "Directed" ? "a -> b" : "both ways";
  return {
    label: `Floyd-Warshall, ${kind.toLowerCase()} O(V^3)`,
    title: `Shortest distance between every pair of nodes over a weighted ${kind === "Directed" ? "[from, to, weight]" : "[node1, node2, weight]"} edge list (${edgeWord}, weight >= 0; negative weights are an error). numNodes is required: a node with no edges never shows up in the edge list. Nodes 0..numNodes-1`,
    folder: "_graphs",
    file: fn,
    usage: GRAPH_USAGE[fn],
    ops: [
      [`${fn}(numNodes, edges) -> dist, a numNodes x numNodes matrix`, "V^3+E"],
      ["dist[a][b] -> shortest distance from a to b. INF if b can't be reached from a (Python: float('inf'), C++: LLONG_MAX / 4), 0 for a to itself", "1"],
    ],
    variant: {
      label: "1-indexed",
      title: "Nodes are 1..numNodes instead of 0..numNodes-1. The matrix is (numNodes + 1) x (numNodes + 1) and node 0's row and column are unused (all INF)",
      storageKey: `templatePicker.oneIndexed.${fn}`,
      on: {
        title: `Shortest distance between every pair of nodes over a weighted ${kind === "Directed" ? "[from, to, weight]" : "[node1, node2, weight]"} edge list (${edgeWord}, weight >= 0; negative weights are an error). numNodes is required: a node with no edges never shows up in the edge list. Nodes 1..numNodes`,
        file: `${fn}.oneIndexed`,
        usage: GRAPH_USAGE[`${fn}.oneIndexed`],
        ops: [
          [`${fn}(numNodes, edges) -> dist, a (numNodes + 1) x (numNodes + 1) matrix`, "V^3+E"],
          ["dist[a][b] -> shortest distance from a to b. INF if b can't be reached from a (Python: float('inf'), C++: LLONG_MAX / 4), 0 for a to itself. Row 0 and column 0 are unused (all INF)", "1"],
        ],
      },
    },
    githubUrl: GITHUB,
  };
};
export const FLOYD_WARSHALL: FillIn[] = [floydWarshall("Directed"), floydWarshall("Undirected")];

// Functional graph breakdown (functionalGraph.*, with a .oneIndexed twin behind the checkbox)
export const FUNCTIONAL_GRAPH: FillIn[] = [
  {
    label: "Functional graph breakdown O(V)",
    title: "Every node has exactly one outgoing edge, so each component is one cycle with tails feeding in. Directed [a, b] edge list (a -> b), one edge per node, so no node count. Nodes 0..len(edges)-1",
    folder: "_graphs",
    file: "functionalGraph",
    usage: FUNCTIONAL_GRAPH_USAGE,
    ops: [
      ["FunctionalGraph(edges) -> fg", "V"],
      ["fg.cycles() -> every cycle, only the nodes on it, in walking order ([1, 2, 3] is 1 -> 2 -> 3 -> 1), each starting at its smallest node, sorted by that node", "1"],
      ["fg.componentId(node) -> which component node is in, for any node: an index into cycles(), 0..len(cycles())-1", "1"],
      ["fg.numEdgesToCrossBeforeCycle(node) -> edges node crosses before being part of a cycle, 0 if it's on one", "1"],
      ["fg.firstCycleNodeHit(node) -> the first cycle node node's walk reaches, itself if it's on a cycle", "1"],
      ["fg.kthNext(node, k) -> where node is after k steps, any k >= 0. O(1) once k reaches the cycle, else O(log V)", "log(V)"],
      ["fg.stepsFromTo(a, b) -> steps to get from a to b, or None (C++: -1) if a never reaches b", "1"],
      ["fg.components() -> per component in componentId order: (cycle, tails), each tail a walk from a node nothing points to, stopping at the first node already listed (included). O(V) total", "1"],
    ],
    variant: {
      label: "1-indexed",
      title: "Nodes are 1..len(edges) instead of 0..len(edges)-1",
      storageKey: "templatePicker.oneIndexed.functionalGraph",
      on: {
        title: "Every node has exactly one outgoing edge, so each component is one cycle with tails feeding in. Directed [a, b] edge list (a -> b), one edge per node, so no node count. Nodes 1..len(edges)",
        file: "functionalGraph.oneIndexed",
        usage: FUNCTIONAL_GRAPH_USAGE_ONE_INDEXED,
      },
    },
    githubUrl: GITHUB,
  },
];

// Undirected connected components (undirectedComponents.*)
export const UNDIRECTED_COMPONENTS: FillIn[] = [
  {
    label: "Connected components, undirected O(V + E)",
    title: "Undirected [node1, node2] edge list plus numNodes and oneIndexed (a node with no edges is still its own component). Returns each component's nodes and its edge list",
    folder: "_graphs",
    file: "undirectedComponents",
    usage: GRAPH_USAGE["undirectedComponents"],
    ops: [
      ["undirectedComponents(edges, numNodes, oneIndexed: bool) -> one (nodes, edgeList) per component, ordered by smallest node", "V+E"],
    ],
    githubUrl: GITHUB,
  },
];

// Cycle checks (hasCycleDirected.* / hasCycleUndirected.*)
export const CYCLE_CHECKS: FillIn[] = [
  {
    label: "Has a cycle, directed O(V + E)",
    title: "Directed [a, b] edge list (a -> b), sized from the largest label. True if you can follow edges from some node back to itself",
    folder: "_graphs",
    file: "hasCycleDirected",
    usage: GRAPH_USAGE["hasCycleDirected"],
    ops: [["hasCycleDirected(edges) -> True / False", "V+E"]],
    githubUrl: GITHUB,
  },
  {
    label: "Has a cycle, undirected O(V + E)",
    title: "Undirected [node1, node2] edge list, sized from the largest label. True if there's a loop anywhere (a self-loop or the same edge twice counts)",
    folder: "_graphs",
    file: "hasCycleUndirected",
    usage: GRAPH_USAGE["hasCycleUndirected"],
    ops: [["hasCycleUndirected(edges) -> True / False", "V+E"]],
    githubUrl: GITHUB,
  },
];

// Minimum spanning trees (minimumSpanningTrees.*)
export const MST: FillIn[] = [
  {
    label: "Multiple minimum spanning trees O(E log E)",
    title: "Undirected weighted [node1, node2, weight] edge list, sized from the largest label. One minimum spanning tree per separate piece of the graph (a connected graph gives one): minimum total weight, and the tree path between any two nodes has the smallest possible biggest edge. Does NOT minimize distances",
    folder: "_graphs",
    file: "minimumSpanningTrees",
    usage: GRAPH_USAGE["minimumSpanningTrees"],
    ops: [["minimumSpanningTrees(edges) -> [tree, ...], each tree [[node1, node2, weight], ...] cheapest first, trees ordered by smallest node", "E*log(E)"]],
    githubUrl: GITHUB,
  },
];

// Bridges and articulation points (bridges.* / articulationPoints.*)
export const CUTS: FillIn[] = [
  {
    label: "Bridges O(V + E)",
    title: "Undirected [node1, node2] edge list, sized from the largest label. Every edge whose removal splits its connected piece in two (a repeated edge never is), how many nodes land on each side, and whether removing an edge cuts one node off from another",
    folder: "_graphs",
    file: "bridges",
    usage: GRAPH_USAGE["bridges"],
    ops: [
      ["info = buildBridges(edges)", "V+E"],
      ["info.bridgeEdges -> [[node1, node2], ...] as given, in input order", "1"],
      ["info.isBridge[i] -> whether edges[i] is a bridge", "1"],
      ["info.sides(i) -> (nodes on node1's side, nodes on node2's side) once edges[i] is removed", "1"],
      ["info.separates(i, a, b) -> whether removing edges[i] cuts a off from b", "1"],
    ],
    githubUrl: GITHUB,
  },
  {
    label: "Articulation points O(V + E)",
    title: "Undirected [node1, node2] edge list, sized from the largest label. Every node whose removal splits its component into two or more pieces",
    folder: "_graphs",
    file: "articulationPoints",
    usage: GRAPH_USAGE["articulationPoints"],
    ops: [["articulationPoints(edges) -> [node, ...] increasing", "V+E"]],
    githubUrl: GITHUB,
  },
];

// Bipartite split (bipartiteSplit.*)
export const BIPARTITE: FillIn[] = [
  {
    label: "Bipartite split O(V + E)",
    title: "Undirected [node1, node2] edge list plus numNodes and oneIndexed. The two sides with every edge going between them, or None (C++: possible = false) if there's an odd loop",
    folder: "_graphs",
    file: "bipartiteSplit",
    usage: GRAPH_USAGE["bipartiteSplit"],
    ops: [["bipartiteSplit(edges, numNodes, oneIndexed: bool) -> (side1, side2), or None if impossible", "V+E"]],
    githubUrl: GITHUB,
  },
];
