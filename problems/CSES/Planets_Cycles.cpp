#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n; cin >> n;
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


    vector<int> cycleEntry(n, -1); // what node brings us to a cycle
    vector<int> distToCycle(n, 0);

    auto markDfs = [&](auto&& self, int node, int root, int dist) -> void {
        cycleEntry[node] = root;
        distToCycle[node] = dist;
        for (auto adjN : revG[node]) {
            self(self, adjN, root, dist + 1);
        }
    };

    for (int node = 0; node < n; node++) {
        if (inCycle[node]) {
            markDfs(markDfs, node, node, 0);
        }
    }

    for (int node = 0; node < n; node++) {
        int len = cycles[cycleId[cycleEntry[node]]].size();
        cout << len + distToCycle[node] << " ";
    }

}