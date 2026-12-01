#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/trees/edgeListToTree.cpp
#include <bits/stdc++.h>
using namespace std;

// TEMPLATE BY ISHAAN AGRAWAL, github: ishaanbuildsthings
// edgeList = {{a, b}, {c, d}, ...}
// roots the tree at `root` (any node id) and returns `children`, sized to fit the largest label 0-indexed input ->
// children goes up to children[n-1]; 1-indexed -> up to children[n], children[0] empty and unused
vector<vector<int>> edgeListToTree(const vector<pair<int, int>>& edgeList, int root) {
    int size = root + 1;
    for (auto& [a, b] : edgeList) size = max({size, a + 1, b + 1});
    vector<vector<int>> edgeMap(size);
    for (auto& [a, b] : edgeList) {
        edgeMap[a].push_back(b);
        edgeMap[b].push_back(a);
    }
    vector<vector<int>> children(size);
    vector<int> parent(size, -1);
    vector<int> stk = {root};
    while (!stk.empty()) {
        int node = stk.back();
        stk.pop_back();
        for (int adj : edgeMap[node]) {
            if (adj == parent[node]) continue;
            parent[adj] = node;
            children[node].push_back(adj);
            stk.push_back(adj);
        }
    }
    return children;
}

void solve() {
    int n, c; cin >> n >> c;
    vector<ll> gold(n); for (int i = 0; i < n; i++) cin >> gold[i];
    vector<pair<int,int>> edges;
    for (int i = 0; i < n - 1; i++) {
        int a, b; cin >> a >> b; a--; b--;
        edges.push_back({a, b});
    }

    auto children = edgeListToTree(edges, 0);

    vector<vector<vector<ll>>> cache(n, vector<vector<ll>>(2, vector<ll>(2, 0)));
    vector<vector<vector<bool>>> filled(n, vector<vector<bool>>(2, vector<bool>(2, false)));

    // most gold we get in this subtree given our current gold
    auto dp = [&](auto&& self, int node, int aboveUsed, int mustUse) -> ll {
        if (filled[node][aboveUsed][mustUse]) {
            return cache[node][aboveUsed][mustUse];
        }
        ll currGold = aboveUsed ? (gold[node] - c) : gold[node];
        // ll neighbors = node == 0 ? children[node].size() : (children[node].size() + 1);
        ll res;
        if (mustUse) {
            // we are using our node so we get this for sure
            res = currGold;
            // if we used the above we lose c gold by using us here
            if (aboveUsed) res -= c;
            for (auto child : children[node]) {
                ll useChild = self(self, child, 1, 1);
                ll noUseChild = self(self, child, 1, 0);
                res += max(useChild, noUseChild);
            }
        } else {
            // we aren't using our node so we don't gain any here
            res = 0;
            for (auto child : children[node]) {
                ll useChild = self(self, child, 0, 1);
                ll noUseChild = self(self, child, 0, 0);
                res += max(useChild, noUseChild);
            }
        }
        filled[node][aboveUsed][mustUse] = true;
        cache[node][aboveUsed][mustUse] = res;
        return res;
    };
    ll ans = max(
        dp(dp, 0, 0, 1),
        dp(dp, 0, 0, 0)
    );
    cout << ans << endl;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int tc; cin >> tc;
    while (tc--) solve();
}