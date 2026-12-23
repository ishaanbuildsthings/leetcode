#include <bits/stdc++.h>
using namespace std;
using ll = long long;

void solve() {
    int n; cin >> n;
    vector<ll> A(n); for (int i = 0; i < n; i++) cin >> A[i];

    vector<vector<ll>> cache(n, vector<ll>(2, -1));

    // did i-1 swap with i-2
    auto dp = [&](auto&& self, int i, int prevSwap) -> ll {
        if (i == n) return 0;
        if (cache[i][prevSwap] != -1) {
            return cache[i][prevSwap];
        }
        ll prev;
        if (i == 0) {
            prev = A[i];
        } else {
            if (prevSwap == 0) {
                prev = A[i-1];
            } else {
                prev = A[i-2];
            }
        }

        // cout << "prev: " << prev << endl;

        ll diff = abs(A[i] - prev);
        ll ifStay = diff + self(self, i + 1, 0);
        ll res = ifStay;

        if (i < n - 1) {
            ll diffRight = abs(A[i] - A[i+1]);
            ll ifSwap;
            if (i != 0) {
                ifSwap = diffRight + abs(A[i+1] - prev) + self(self, i + 2, 1);
            } else {
                ifSwap = diffRight + self(self, i + 2, 1);
                // cout << "swap at i=" << i << ", is: " << ifSwap << endl;
            }
            res = min(res, ifSwap);
        }
        // cout << "ROOT SWAP: "

        cache[i][prevSwap] = res;
        return res;
    };

    ll ans = dp(dp, 0, 0);
    cout << ans << endl;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int t; cin >> t;
    while (t--) solve();
}