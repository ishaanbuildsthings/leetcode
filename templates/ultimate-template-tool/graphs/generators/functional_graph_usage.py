def usageText(one, cpp):
    L = (lambda *xs: "{" + ", ".join(map(str, xs)) + "}") if cpp else (lambda *xs: "[" + ", ".join(map(str, xs)) + "]")
    nodes = ("1..edges.size()" if cpp else "1..len(edges)") if one else ("0..edges.size()-1" if cpp else "0..len(edges)-1")
    none = "-1" if cpp else "None"
    cyc = L(L(1, 3, 9), L(2), L(4, 10))
    t2 = "" if one else L(0, 2)
    if cpp:
        rows = [(L(1, 3, 9), L(L(5, 6, 3), L(7, 3), L(11, 6))), (L(2), L(t2) if t2 else "{}"), (L(4, 10), L(L(8, 4)))]
        w = max(len(c) for c, _ in rows)
        compsEx = [f"  components()[{i}].cycle -> {c.ljust(w)}   components()[{i}].tails -> {t}" for i, (c, t) in enumerate(rows)]
        compsRet = "  Returns one {cycle, tails} per component, in componentId order. Every node is listed once as a"
        cycleWord, tailsWord = ".cycle", "the .tails"
    else:
        compsEx = [f"  [({L(1, 3, 9)}, {L(L(5, 6, 3), L(7, 3), L(11, 6))}), ({L(2)}, {L(t2) if t2 else '[]'}), ({L(4, 10)}, {L(L(8, 4))})]"]
        compsRet = "  Returns one (cycle, tails) per component, in componentId order. Every node is listed once as a"
        cycleWord, tailsWord = "the cycle", "its tails"
    ctor = ("FunctionalGraph fg(edges);" if cpp else "fg = FunctionalGraph(edges)")
    edgesType = "vector<array<int, 2>> {{from, to}, ...}" if cpp else "[[from, to], ...]"
    lines = [
        ctor,
        f"  edges is a list of directed edges {edgesType}, with exactly one edge leaving",
        f"  each node, so the nodes are {nodes} (it errors otherwise)" + ("; there is no node 0" if one else ""),
        "",
        f"fg.cycles() -> a list of every cycle, e.g. {cyc}",
        "  Only nodes inside cycles, never the nodes on tails leading into them. Each cycle is in walking",
        "  order (1 -> 3 -> 9 -> 1) and starts at its smallest node. Here 2 points to itself",
        "",
        "fg.componentId(node) -> which component node is in, e.g. 1",
        "  Works for every node, on a cycle or not. It's an index into fg.cycles(), from 0 up to",
        f"  {'fg.cycles().size()' if cpp else 'len(fg.cycles())'} - 1. So a node can have componentId 0 and be in the 0th cycle's",
        "  component without being on that cycle itself",
        "",
        "fg.numEdgesToCrossBeforeCycle(node) -> edges node crosses before it's inside a cycle, e.g. 2",
        "  0 if node is already on a cycle",
        "",
        "fg.firstCycleNodeHit(node) -> the first cycle node that node reaches, e.g. 3",
        "  node itself if it's already on a cycle",
        "",
        "fg.kthNext(node, k) -> the node you land on after k steps from node, e.g. 9",
        "  Any k >= 0, even 10^18. kthNext(node, 0) is node",
        "",
        "fg.stepsFromTo(a, b) -> how many steps it takes to walk from a to b, e.g. 4",
        f"  {none} if a never reaches b, 0 if a == b",
        "",
        "fg.components() -> the full structure of the cycles and their tails",
        compsRet,
        "  new node, so the total output is O(V) even when many tails share one long stretch",
        "",
        "  A tail is a walk that starts at a node nothing points to and follows edges until it reaches a",
        "  node that's already listed: a cycle node, or a node from an earlier tail. That stopping node",
        "  is included as the tail's last entry, so you can see where the tail joins",
        "",
        "  Example, with cycle 1 -> 3 -> 9 -> 1 and edges 5 -> 6, 6 -> 3, 7 -> 3, 11 -> 6:",
    ] + compsEx + [
        "",
        f"  First comes {cycleWord}, exactly as fg.cycles() gives it: {L(1, 3, 9)}",
        "",
        f"  Then {tailsWord}, ordered by starting node:",
        f"    {L(5, 6, 3).ljust(10)} is 5 -> 6 -> 3, reaching the cycle at 3",
        f"    {L(7, 3).ljust(10)} is 7 -> 3, reaching the cycle at 3",
        f"    {L(11, 6).ljust(10)} is 11 -> 6, stopping at 6 because the tail starting at 5 already listed it.",
        f"    {''.ljust(10)} It doesn't repeat 6 -> 3: follow 6 in the earlier tail to reach the cycle",
    ]
    lines += ["",
              "Build O(V) time and space. Every method is O(1) except kthNext, which is O(log V) when k",
              "stops before reaching the cycle. " + ("Invalid nodes or a negative k throw invalid_argument" if cpp
                                                     else "Invalid nodes or a negative k raise ValueError")]
    return lines

# the example graph behind the text, to check it
def exampleEdges(one):
    e = [(1, 3), (3, 9), (9, 1), (2, 2), (4, 10), (10, 4), (5, 6), (6, 3), (7, 3), (8, 4), (11, 6)]
    return e if one else e + [(0, 2)]
