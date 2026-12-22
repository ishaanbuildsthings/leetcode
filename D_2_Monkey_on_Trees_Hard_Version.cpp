#include <bits/stdc++.h>
using namespace std;
using ll = long long;


// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/hash-tables/hashMap.cpp
#include <bits/stdc++.h>
#include <ext/pb_ds/assoc_container.hpp>
using namespace std;
using namespace __gnu_pbds;
using ll = long long;

// Hash for the keys: splitmix64 with a random seed picked when the program starts, so anti-hash tests can't force
// collisions. Integers cost one splitmix64; pairs two; strings one per 8 characters.
struct FastHash {
    static uint64_t splitmix64(uint64_t x) {
        x += 0x9e3779b97f4a7c15ULL;
        x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
        x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
        return x ^ (x >> 31);
    }
    static uint64_t seed() {
        static const uint64_t s = splitmix64(chrono::steady_clock::now().time_since_epoch().count());
        return s;
    }
    template <class T, enable_if_t<is_integral_v<T>, int> = 0>
    size_t operator()(T x) const { return splitmix64((uint64_t)x + seed()); }
    template <class A, class B>
    size_t operator()(const pair<A, B>& p) const { return splitmix64((*this)(p.first) ^ (uint64_t)p.second); }
    size_t operator()(const string& s) const {
        uint64_t h = seed() ^ s.size();
        size_t i = 0;
        for (; i + 8 <= s.size(); i += 8) {
            uint64_t chunk;
            memcpy(&chunk, s.data() + i, 8);
            h = splitmix64(h ^ chunk);
        }
        uint64_t tail = 0;
        memcpy(&tail, s.data() + i, s.size() - i);
        return splitmix64(h ^ tail);
    }
};

// hash_map<K, V>: an unordered map, a pb_ds gp_hash_table (open addressing), much faster than std::unordered_map and
// unhackable thanks to FastHash. Every operation below is O(1) expected.
template <class K, class V> using hash_map = gp_hash_table<K, V, FastHash>;

// ============================================================================ KEY AND VALUE TYPES
// Keys work out of the box for:
//   any integer type      hash_map<int, ...>, hash_map<ll, ...>, hash_map<char, ...>, hash_map<uint64_t, ...>, ...
//   a pair of integers    hash_map<pair<int, int>, ...>, hash_map<pair<ll, ll>, ...>, ...
//   string                hash_map<string, ...>
// Anything else as a key (tuple, vector, double, a struct) needs its own operator() added to FastHash.
// Values can be any type: hash_map<int, int>, hash_map<string, vector<int>>, hash_map<ll, pair<int, int>>,
// hash_map<int, hash_map<int, int>> (a map of maps works), ...
//
// ============================================================================ MAKING ONE
//   hash_map<int, int> cnt;                                    // empty
//   hash_map<int, int> cnt;  for (int x : arr) cnt[x]++;       // count occurrences
//   hash_map<string, vector<int>> positions;                   // values can be containers
//   hash_map<pair<int, int>, ll> best;                         // pair keys
//
// ============================================================================ ADDING, CHANGING, REMOVING
//   cnt[7] = 3;                         // set the value for 7 (adds 7 if it's new)
//   cnt[7]++;                           // a missing key starts at 0 (int, ll), "" (string), {} (vector), ...
//   positions["abc"].push_back(i);      // same: a missing key starts as an empty vector
//   best[{r, c}] = 10;                  // pair keys: braces build the pair
//   cnt.insert({7, 3});                 // add 7 -> 3 only if 7 isn't there yet (never overwrites)
//   cnt.erase(7);                       // remove key 7 (nothing happens if it isn't there)
//   bool removed = cnt.erase(7);        // true if 7 was there and got removed
//   cnt.clear();                        // remove everything
//
// ============================================================================ IS A KEY IN THE MAP?
// There is NO .count() and NO .contains() on gp_hash_table: always compare find() against end().
// Careful: reading cnt[k] to check ADDS k (with value 0). Use find when you only want to look.
//   if (cnt.find(7) != cnt.end()) { ... }        // 7 IS a key
//   if (cnt.find(7) == cnt.end()) { ... }        // 7 is NOT a key
//   bool has = cnt.find(7) != cnt.end();
//
// ============================================================================ READING A VALUE
//   int v = cnt[7];                     // the value, or adds 7 with value 0 first if it's missing
//   auto it = cnt.find(7);              // look without adding:
//   if (it != cnt.end()) { int v = it->second; }        // 7 IS a key: it->first is 7, it->second its value
//   else { }                                            // 7 is NOT a key (it == cnt.end()): nothing added
//   int v = it != cnt.end() ? it->second : -1;          // with a default when missing
//
// ============================================================================ SIZE
//   int n = cnt.size();                 // how many keys
//   if (cnt.empty()) { ... }            // no keys at all
//
// ============================================================================ LOOPING
// The order is arbitrary (it's a hash table) and can change after an insert. Don't insert or erase while looping.
//   for (auto& [key, value] : cnt) { ... }               // keys and values
//   for (auto& [key, value] : cnt) { value *= 2; }       // change values in place (the & matters)
//   for (auto& [key, _] : cnt) { ... }                   // just keys
//   for (auto& [_, value] : cnt) { ... }                 // just values
//   for (auto& [rc, value] : best) { auto [r, c] = rc; } // pair keys, unpacked
//   for (auto& kv : cnt) { kv.first; kv.second; }        // the same without structured bindings
//   vector<int> keys;  for (auto& [key, _] : cnt) keys.push_back(key);   // copy the keys out (sort if needed)
//   // to erase while scanning: collect the keys into a vector first, then erase each one afterwards
//
// ============================================================================ GOTCHAS
//   - .count(), .contains(), .at(), .reserve(), .bucket_count() don't exist (see above for find != end).
//   - cnt[k] on a missing key adds it, so checking with cnt[k] grows the map (and size()). Use find to look.
//   - The order is not insertion order and not sorted.
//   - It uses more memory than unordered_map; for small int keys in [0, n), a plain vector is faster still.

// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/bisects/bisects.cpp
#include<bits/stdc++.h>
using namespace std;

// Works for ints and floats. NaN is not supported.
// "first" functions return arr.size() if nothing qualifies.
// "last" functions return -1 if nothing qualifies.
// Each function is O(log n) or O(1).
// threshold can be a different type from the values (an int array with a long long or a double threshold is fine).


// FOR INCREASING ARRAYS

template<typename T, typename U>
int firstIndexLT(const vector<T>& arr, U threshold) {
    return !arr.empty() && arr[0] < threshold ? 0 : (int)arr.size();
}

template<typename T, typename U>
int lastIndexLT(const vector<T>& arr, U threshold) {
    int index = lower_bound(arr.begin(), arr.end(), threshold) - arr.begin();
    return index - 1;
}

template<typename T, typename U>
int firstIndexLTE(const vector<T>& arr, U threshold) {
    return !arr.empty() && arr[0] <= threshold ? 0 : (int)arr.size();
}

template<typename T, typename U>
int lastIndexLTE(const vector<T>& arr, U threshold) {
    int index = upper_bound(arr.begin(), arr.end(), threshold) - arr.begin();
    return index - 1;
}

template<typename T, typename U>
int firstIndexGT(const vector<T>& arr, U threshold) {
    return upper_bound(arr.begin(), arr.end(), threshold) - arr.begin();
}

template<typename T, typename U>
int lastIndexGT(const vector<T>& arr, U threshold) {
    return !arr.empty() && arr.back() > threshold ? (int)arr.size() - 1 : -1;
}

template<typename T, typename U>
int firstIndexGTE(const vector<T>& arr, U threshold) {
    return lower_bound(arr.begin(), arr.end(), threshold) - arr.begin();
}

template<typename T, typename U>
int lastIndexGTE(const vector<T>& arr, U threshold) {
    return !arr.empty() && arr.back() >= threshold ? (int)arr.size() - 1 : -1;
}


// FOR DECREASING ARRAYS
// Passing greater<>() tells lower_bound / upper_bound the array is sorted
// in decreasing order.

template<typename T, typename U>
int firstIndexLTDecreasing(const vector<T>& arr, U threshold) {
    return upper_bound(arr.begin(), arr.end(), threshold, greater<>()) - arr.begin();
}

template<typename T, typename U>
int lastIndexLTDecreasing(const vector<T>& arr, U threshold) {
    return !arr.empty() && arr.back() < threshold ? (int)arr.size() - 1 : -1;
}

template<typename T, typename U>
int firstIndexLTEDecreasing(const vector<T>& arr, U threshold) {
    return lower_bound(arr.begin(), arr.end(), threshold, greater<>()) - arr.begin();
}

template<typename T, typename U>
int lastIndexLTEDecreasing(const vector<T>& arr, U threshold) {
    return !arr.empty() && arr.back() <= threshold ? (int)arr.size() - 1 : -1;
}

template<typename T, typename U>
int firstIndexGTDecreasing(const vector<T>& arr, U threshold) {
    return !arr.empty() && arr[0] > threshold ? 0 : (int)arr.size();
}

template<typename T, typename U>
int lastIndexGTDecreasing(const vector<T>& arr, U threshold) {
    int index = lower_bound(arr.begin(), arr.end(), threshold, greater<>()) - arr.begin();
    return index - 1;
}

template<typename T, typename U>
int firstIndexGTEDecreasing(const vector<T>& arr, U threshold) {
    return !arr.empty() && arr[0] >= threshold ? 0 : (int)arr.size();
}

template<typename T, typename U>
int lastIndexGTEDecreasing(const vector<T>& arr, U threshold) {
    int index = upper_bound(arr.begin(), arr.end(), threshold, greater<>()) - arr.begin();
    return index - 1;
}



const int INF = INT_MAX / 4;

void solve() {
    int n; cin >> n;
    ll k; cin >> k;

    // cout << "n: " << n << " k: " << k << endl;

    vector<ll> xs(n);
    vector<ll> hs(n);
    vector<ll> tots(n);
    for (int i = 0; i < n; i++) {
        ll x, h; cin >> x >> h;
        xs[i] = x;
        hs[i] = h;
        tots[i] = x + h;
    }
    // for (auto x : xs) cout << x << " ";
    // cout << endl;
    // for (auto x : tots) cout << x << " ";

    hash_map<ll, vector<int>> vtoi;
    for (int i = 0; i < n; i++) {
        ll tot = tots[i];
        vtoi[tot].push_back(i);
    }

    vector<bool> chainRight(n, false);
    vector<bool> chainLeft(n, false);
    chainRight[n - 1] = true;
    chainLeft[0] = true;

    ll mnChain = tots.back();
    for (int i = n - 2; i >= 0; i--) {
        ll v = tots[i];
        if (v + 1 == mnChain) {
            mnChain = v;
        }
        if (v >= mnChain) {
            chainRight[i] = true;
        }
    }

    ll mxChain = tots[0];
    for (int i = 1; i < n; i++) {
        ll v = tots[i];
        if (v - 1 == mxChain) {
            mxChain = v;
        }
        if (v <= mxChain) {
            chainLeft[i] = true;
        }
    }

    vector<int> cache(n, -1);

    vector<int> nextIdx(n, n);
    for (auto& [v, bucket] : vtoi) {
        for (int i = 0; i < bucket.size() - 1; i++) {
            int idx = bucket[i];
            int next = bucket[i+1];
            nextIdx[idx] = next;
        } 
    }

    // min destructions needed
    auto dp = [&](auto&& self, int i) -> int {
        // cerr << "dp called on i=" << i << endl;
        if (i == n - 1) {
            return INF;
        }

        if (cache[i] != -1) {
            // cerr << "reading cache" << endl;
            return cache[i];
        }

        // cerr << "reading chain right" << endl;
        if (!chainRight[i]) {
            return 0;
        }


        ll v = tots[i];
        // cerr << "reading bucket" << endl;
        auto& bucket = vtoi[v];

        // cerr << "reading next idx" << endl;

        // if we break this, they move to the next in the same bucket
        int nextIdxSameVal = nextIdx[i];
        int ifBreak;
        if (nextIdxSameVal == n) {
            ifBreak = 1;
        } else {
            ifBreak = 1 + self(self, nextIdxSameVal);
        }

        int res = ifBreak;
        if (i == 0) {
            res = INF; // cant break at 0
        }

        if (v + 1 >= tots.back()) {
            cache[i] = res;
            return res;
        }

        // cerr << "reading above val" << endl;

        // if we don't break this, they get to chain up
        auto& aboveBucket = vtoi[v + 1];

        // cerr << "first index gte" << endl;
        int earlyBucketIdx = firstIndexGTE(aboveBucket, i);

        if (earlyBucketIdx != aboveBucket.size()) {
            // cerr << "reading from above bucjket" << endl;
            int earlyIdx = aboveBucket[earlyBucketIdx];
    
            // cerr << "allowing to chain" << endl;
            int ifLetChain = self(self, earlyIdx);
    
            res = min(res, ifLetChain);
        }

        cache[i] = res;
        return res;
    };



    ll rests = 0;
    bool fail = false;

    int i = 0;
    while (i < n) {
        // cout << "i is: " << i << endl;
        ll tot = tots[i];
        if (tot >= tots.back()) {
            // cout << "bigger than back, breaking" << endl;
            break;
        }
        // find next bigger
        if (vtoi.find(tot + 1) == vtoi.end()) {
            fail = true;
            break;
        }
        auto& bucket = vtoi[tot+1];
        // find the leftmost bucket index where bucket[bucketIdx] >= i
        int L = 0;
        int R = bucket.size() - 1;
        int resI = -1;
        while (L <= R) {
            int M = (L + R) / 2;
            if (bucket[M] >= i) {
                resI = M;
                R = M - 1;
            } else {
                L = M + 1;
            }
        }
        if (resI == -1) {
            fail = true;
            break;
        }
        int rawIdx = bucket[resI];
        rests++;
        i = rawIdx;
    }

    // cout << "vanilla rests is: " << rests << endl;

    // cerr << "made it past loop" << endl;

    if (fail) {
        // cout << "straight up could not reach with no removals, ret -1" << endl;
        cout << -1 << '\n';
        return;
    }
    // cerr << "starting dp" << endl;
    int mn = dp(dp, 0);
    // cout << "dp res is: " << mn << endl;
    if (k >= mn) {
        // cout << "k is sufficient to break res, ret -1" << endl;
        cout << -1 << '\n';
        return;
    }
    cout << rests << '\n';

    // cerr << "made it past res" << endl;


}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int t; cin >> t;
    while (t--) solve();
}