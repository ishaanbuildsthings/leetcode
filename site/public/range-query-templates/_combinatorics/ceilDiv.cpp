// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/combinatorics/ceilDiv.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// ceil(a / b), exact for any signs (b != 0), with no floats and nothing that can overflow along the way (unlike
// (a + b - 1) / b). C++'s / rounds toward 0, which is already up when the answer is negative; so it adds 1 only when
// something was cut off and the answer is positive (a and b have the same sign). Works for int, ll, __int128 and
// unsigned types, mixed too (ceilDiv(x, 2) with x an ll is done in ll); just don't mix a negative signed number with
// an unsigned one (C++ turns the negative one into a huge unsigned). The one input with no answer in the type:
// ceilDiv(LLONG_MIN, -1) (the answer, 2^63, doesn't fit in ll).
// ceilDiv(7, 2) -> 4, ceilDiv(-7, 2) -> -3, ceilDiv(7, -2) -> -3, ceilDiv(6, 3) -> 2
// O(1)
template <class A, class B>
common_type_t<A, B> ceilDiv(A a_, B b_) {
    common_type_t<A, B> a = a_, b = b_;
    return a / b + (a % b != 0 && (a < 0) == (b < 0));
}
