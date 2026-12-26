// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/interactive/interactive.cpp
#include<bits/stdc++.h>
using namespace std;

// ask(5) prints "? 5"
// ask(2, 7) prints "? 2 7"
// ask(true, 2.5) prints "? 1 2.5"
// WRONG: ask(arr) with a vector, since we cannot default cout a vector
template<typename... Args>
long long ask(Args... args) {
    cout << '?';
    ((cout << ' ' << args), ...);
    cout << endl;
    long long reply;
    cin >> reply;
    return reply;
}

// answer(6) prints "! 6"
template<typename... Args>
void answer(Args... args) {
    cout << '!';
    ((cout << ' ' << args), ...);
    cout << endl;
}


// example: guess hidden in 1...n, we get back 1 or 0
long long findHiddenNumber(long long n) {
    long long lo = 1;
    long long hi = n;
    while (lo < hi) {
        long long mid = lo + (hi - lo + 1) / 2;
        if (ask(mid)) {
            lo = mid;
        } else {
            hi = mid - 1;
        }
    }
    return lo;
}
