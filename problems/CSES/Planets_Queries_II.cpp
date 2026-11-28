#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, q; cin >> n >> q;
    vector<int> nxt(n, -1);
    vector<int> indeg(n, 0);
    for (int i = 0; i < n; i++) {
        int target; cin >> target; target--;
        nxt[i] = target;
        indeg[target]++;
    }

    vector<int> noIndeg;
    vector<bool> inCycle(n, true);
    for (int node = 0; node < n; node++) {
        if (indeg[node] == 0) {
            noIndeg.push_back(node);
        }
    }
    while (noIndeg.size()) {
        int nodeWithNoIndeg = noIndeg.back(); noIndeg.pop_back();
        inCycle[nodeWithNoIndeg] = false;
        indeg[nxt[nodeWithNoIndeg]]--;
        if (indeg[nxt[nodeWithNoIndeg]] == 0) {
            noIndeg.push_back(nxt[nodeWithNoIndeg]);
        }
    }

    vector<vector<int>> cycles;
    vector<int> cycleId(n, -1); // only for nodes directly on the cycle
    vector<int> posInCycle(n, -1);
    vector<bool> used(n, false);

    auto dfs = [&](auto&& self, int node, vector<int>& cycle, int pos) -> void {
        if (cycle.size() && node == cycle[0]) {
            return;
        }
        posInCycle[node] = pos;
        used[node] = true;
        cycle.push_back(node);
        self(self, nxt[node], cycle, pos + 1);
    };

    int nextCycleId = 0;
   
    for (int node = 0; node < n; node++) {
        if (!inCycle[node]) continue;
        if (used[node]) continue;
        vector<int> cycle;
        dfs(dfs, node, cycle, 0);
        for (auto pathNode : cycle) {
            cycleId[pathNode] = nextCycleId;
        }
        nextCycleId++;
        cycles.push_back(cycle);
    }

    vector<vector<int>> revG(n); // maps nodes -> reverse, only if reverse is not in the cycle
    for (int node = 0; node < n; node++) {
        if (inCycle[node]) continue;
        revG[nxt[node]].push_back(node);
    }

    vector<int> order; // holds visited nodes, starting from points on the cycles and going out to the tails via reverse graph
    vector<int> tin(n, -1);
    vector<int> tout(n, -1);
    vector<int> cycleEntry(n, -1); // what node brings us to a cycle
    vector<int> distToCycle(n, 0);
    int timer = 0;

    auto markDfs = [&](auto&& self, int node, int root, int dist) -> void {
        order.push_back(node);
        tin[node] = timer++;
        cycleEntry[node] = root;
        distToCycle[node] = dist;
        for (auto adjN : revG[node]) {
            self(self, adjN, root, dist + 1);
        }
        order.push_back(node);
        tout[node] = timer++;
    };

    for (int node = 0; node < n; node++) {
        if (inCycle[node]) {
            markDfs(markDfs, node, node, 0);
        }
    }

    while (q--) {
        int a, b; cin >> a >> b; a--; b--;
        int cycA = cycleId[cycleEntry[a]];
        int cycB = cycleId[cycleEntry[b]];
        // different component
        if (cycA != cycB) {
            cout << -1 << endl;
            continue;
        }
        int cycleSize = cycles[cycA].size();
        // both in cycle
        if (inCycle[a] && inCycle[b]) {
            int p1 = posInCycle[a];
            int p2 = posInCycle[b];
            if (p1 > p2) {
                p2 += cycleSize;
            }
            int d = p2 - p1;
            cout << d << endl;
            continue;
        }
        // neither in cycle
        if (!inCycle[a] && !inCycle[b]) {
            // a is inside b's reverse dfs, so a comes to b
            if (tin[a] >= tin[b] && tin[a] <= tout[b]) {
                int d = distToCycle[a] - distToCycle[b];
                cout << d << endl;
                continue;
            }
            // not doable
            cout << -1 << endl;
            continue;
        }
        // a in cycle, b on tail
        if (inCycle[a]) {
            cout << -1 << endl;
            continue;
        }
        // a in tail b in cycle
        int p1 = posInCycle[cycleEntry[a]];
        int p2 = posInCycle[b];
        if (p1 > p2) {
            p2 += cycleSize;
        }
        cout << distToCycle[a] + (p2 - p1) << endl;


    }


    // vector<vector<int>> tailsFlowingIn(n); // all first tail nodes that flow into my node, my node must be on a cycle
    // for (int node = 0; node < n; node++) {
    //     if (inCycle[node]) continue;
    //     int target = nxt[node];
    //     if (!inCycle[target]) continue;
    //     tailsFlowingIn[target].push_back(node);
    // }

    // vector<int> prev(n, -1);
    // for (int node = 0; node < n; node++) {
    //     prev[nxt[node]] = node;
    // }

    // vector<vector<int>> revG(n); // reverse graph for parts outside the cycle
    // for (int intake = 0; intake < n; intake++) {
    //     vector<int>& tails = tailsFlowingIn[intake];
    //     for (auto tail : tails) {
    //         revG[intake].push_back(tail);
    //     }
    // }
    // for (int node = 0; node < n; node++) {
    //     if (!inCycle[node] && !inCycle[prev[node]]) {
    //         revG[node].push_back(prev[node]);
    //     }
    // }

    // int timer = 0;
    // vector<int> order; // holds time in and time out only for things not in a cycle
    // vector<int> tin(n, -1);
    // vector<int> tout(n, -1);
    // vector<int> distFromCycle(n, -1);

    // auto markTime = [&](auto&& self, int node, int dist) -> void {
    //     distFromCycle[node] = dist;
    //     order.push_back(node);
    //     tin[node] = timer++;
    //     for (auto adjN : revG[node]) {
    //         self(self, adjN, dist + 1);
    //     }
    //     order.push_back(node);
    //     tout[node] = timer++;
    // };

    // for (int node = 0; node < n; node++) {
    //     if (!inCycle[node]) continue;
    //     for (auto adjN : revG[node]) {
    //         markTime(markTime, adjN, 1);
    //     }
    // }





}