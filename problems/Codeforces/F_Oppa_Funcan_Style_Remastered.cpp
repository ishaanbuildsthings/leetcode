#include <bits/stdc++.h>
using namespace std;
using ll = long long;


// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/primes/Primes.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;
using u64 = unsigned long long;

// primeFactorize(360) -> {{2, 3}, {3, 2}, {5, 1}}        primeFactorize(1) -> {}

// ============================================================== ONE BIG NUMBER (no setup, any x < 2^64)
u64 mulMod(u64 a, u64 b, u64 mod) { return (u64)((__uint128_t)a * b % mod); }

u64 powMod(u64 base, u64 exponent, u64 mod) {
    u64 result = 1 % mod;
    for (base %= mod; exponent; exponent >>= 1, base = mulMod(base, base, mod))
        if (exponent & 1) result = mulMod(result, base, mod);
    return result;
}

// O(log x) -- true if x is prime; deterministic Miller-Rabin, exact for every x < 2^64
bool isPrime(u64 x) {
    if (x < 2) return false;
    for (u64 p : {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37})
        if (x % p == 0) return x == p;
    u64 d = x - 1;
    int s = 0;
    while (d % 2 == 0) d /= 2, s++;
    for (u64 a : {2ULL, 325ULL, 9375ULL, 28178ULL, 450775ULL, 9780504ULL, 1795265022ULL}) {
        if (a % x == 0) continue;
        u64 y = powMod(a, d, x);
        if (y == 1 || y == x - 1) continue;
        bool composite = true;
        for (int i = 0; i < s - 1 && composite; i++) {
            y = mulMod(y, y, x);
            if (y == x - 1) composite = false;
        }
        if (composite) return false;
    }
    return true;
}

u64 pollardRho(u64 n) {
    // a non-trivial factor of the composite n (randomized)
    if (n % 2 == 0) return 2;
    static mt19937_64 rng(chrono::steady_clock::now().time_since_epoch().count());
    while (true) {
        u64 c = rng() % (n - 1) + 1, x = rng() % n, y = x, d = 1;
        auto f = [&](u64 v) { return (mulMod(v, v, n) + c) % n; };
        while (d == 1) {
            x = f(x), y = f(f(y));
            d = gcd(x > y ? x - y : y - x, n);
        }
        if (d != n) return d;
    }
}

// about x^(1/4) expected (randomized) -- {{prime, exponent}, ...} sorted by prime, for any 1 <= x < 2^64
vector<pair<u64, int>> primeFactorize(u64 x) {
    if (x < 1) throw invalid_argument("primeFactorize: needs x >= 1");
    vector<u64> found;
    for (u64 p : {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37})
        while (x % p == 0) x /= p, found.push_back(p);
    vector<u64> stack;
    if (x > 1) stack.push_back(x);
    while (!stack.empty()) {
        u64 m = stack.back();
        stack.pop_back();
        if (isPrime(m)) {
            found.push_back(m);
        } else {
            u64 d = pollardRho(m);
            stack.push_back(d), stack.push_back(m / d);
        }
    }
    sort(found.begin(), found.end());
    vector<pair<u64, int>> res;
    for (u64 p : found) {
        if (!res.empty() && res.back().first == p) res.back().second++;
        else res.push_back({p, 1});
    }
    return res;
}

unordered_map<ll, vector<ll>> distCache; // k -> cheapest total for each remainder

// ok so i want to reach N, say N is 100 and my prime factors are 3 5 7

// ill have nodes 0 1 and 2, and i want the minimum distance to get to node 1, is that correct

// if i can get to node 1 with a cost of 7 (which is the min) and that cost is <= n then clearly i can reach n
const vector<ll>& getDist(ll k, const vector<ll>& primesOfK) {
    if (distCache.count(k)) return distCache[k];

    ll mod = primesOfK[0];
    vector<ll> dist(mod, LLONG_MAX);
    priority_queue<pair<ll, ll>, vector<pair<ll, ll>>, greater<>> heap; // {total, remainder}
    dist[0] = 0;
    heap.push({0, 0});
    while (!heap.empty()) {
        auto [total, remainder] = heap.top();
        heap.pop();
        if (total > dist[remainder]) continue;
        for (int i = 1; i < primesOfK.size(); i++) {
            ll newTotal = total + primesOfK[i];
            ll newRemainder = newTotal % mod;
            if (newTotal < dist[newRemainder]) {
                dist[newRemainder] = newTotal;
                heap.push({newTotal, newRemainder});
            }
        }
    }
    distCache[k] = dist;
    return distCache[k];
}

void solveWithGraph(ll n, ll k, const vector<ll>& primesOfK) {
    const auto& dist = getDist(k, primesOfK);
    cout << (n >= dist[n % primesOfK[0]] ? "YES" : "NO") << "\n";
}

void solveWithMath(ll n, const vector<ll>& primesOfK) {
    if (primesOfK.size() == 0) { // k = 1
        cout << "NO" << '\n';
        return;
    }
    ll small = primesOfK[0];
    if (primesOfK.size() == 1) {
        cout << (n % small == 0 ? "YES" : "NO") << "\n";
        return;
    }
    ll large = primesOfK[1];
    ll inverse = powMod(large, small - 2, small); // copies of large that give remainder 1
    ll copies = (n % small) * inverse % small; // copies of large that give n's remainder
    cout << (copies * large <= n ? "YES" : "NO") << "\n";
}

unordered_map<ll, vector<pair<u64, int>>> factorCache;
void solve() {
    ll n, k; cin >> n >> k;
    if (!factorCache.count(k)) {
        factorCache[k] = primeFactorize(k);
    }
    const auto& facs = factorCache[k];
    vector<ll> primes;
    for (auto [p, e] : facs) {
        primes.push_back(p);
    }


    // at least 3 prime factors, so smallest prime factor is at most1e5
    if (facs.size() >= 3) {
        solveWithGraph(n, k, primes);
    } else {
        solveWithMath(n, primes);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int t; cin >> t;
    while (t--) solve();
}