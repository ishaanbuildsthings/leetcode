// Construct an AND sparse table

// O(n log n) build time
// O(1) query range AND
// ✅ Passed a question
// ⚠️ Not optimized, also my style is a bit weird as I populate sparse[power][left] even when it would go past the right edge, might be slower to build

#include <bits/stdc++.h>
using namespace std;

struct SparseMx {
    int n;
    int LOG;
    vector<vector<int>> sparse; // sparse[power][left] is the AND for that range
    SparseMx(const vector<int>& arr) {
        n = arr.size();
        LOG = 32 - __builtin_clz(n);
        sparse.resize(LOG, vector<int>(n));
        for (int i = 0; i < n; i++) {
            sparse[0][i] = arr[i];
        }
        for (int power = 1; power < LOG; power++) {
            int width = 1 << power;
            int halfWidth = width / 2;
            for (int left = 0; left < n; left++) {
                int mxLeft = sparse[power-1][left];
                int rightEdge = left + halfWidth;
                if (rightEdge < n) {
                    mxLeft = max(mxLeft, sparse[power-1][rightEdge]);
                }
                sparse[power][left] = mxLeft;
            }
        }
    }
    int query(int l, int r) {
        int width = r - l + 1;
        int maxPow = 31 - __builtin_clz(width);
        int powWidth = 1 << maxPow;
        int left = sparse[maxPow][l];
        int right = sparse[maxPow][l + width - powWidth];
        return max(left, right);
    }
};

struct SparseMn {
    int n;
    int LOG;
    vector<vector<int>> sparse; // sparse[power][left] is the AND for that range
    SparseMn(const vector<int>& arr) {
        n = arr.size();
        LOG = 32 - __builtin_clz(n);
        sparse.resize(LOG, vector<int>(n));
        for (int i = 0; i < n; i++) {
            sparse[0][i] = arr[i];
        }
        for (int power = 1; power < LOG; power++) {
            int width = 1 << power;
            int halfWidth = width / 2;
            for (int left = 0; left < n; left++) {
                int mxLeft = sparse[power-1][left];
                int rightEdge = left + halfWidth;
                if (rightEdge < n) {
                    mxLeft = min(mxLeft, sparse[power-1][rightEdge]);
                }
                sparse[power][left] = mxLeft;
            }
        }
    }
    int query(int l, int r) {
        int width = r - l + 1;
        int maxPow = 31 - __builtin_clz(width);
        int powWidth = 1 << maxPow;
        int left = sparse[maxPow][l];
        int right = sparse[maxPow][l + width - powWidth];
        return min(left, right);
    }
};



class Solution {
public:
    long long countSubarrays(vector<int>& nums, long long k) {
        long long res = 0;
        SparseMx mx = SparseMx(nums);
        SparseMn mn = SparseMn(nums);
        int n = nums.size();
        for (int l = 0; l < n; l++) {
            int resI = -1;
            int left = l;
            int right = n - 1;
            while (left <= right) {
                int m = (right + left) / 2;
                long long width = m - l + 1;
                long long score = (0LL + mx.query(l, m) - mn.query(l, m)) * width;
                if (score <= k) {
                    resI = m;
                    left = m + 1;
                } else {
                    right = m - 1;
                }
            }
            if (resI != -1) {
                int size = resI - l + 1;
                res += size;
            }
        }
        return res;
    }
};