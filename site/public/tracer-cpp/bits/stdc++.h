// Stand-in for GCC's <bits/stdc++.h> (the browser compiler is clang with libc++, which has no such file):
// every standard header, plus GCC-only helpers that CP code often uses.
#pragma once
#include <algorithm>
#include <any>
#include <array>
#include <bit>
#include <bitset>
#include <cassert>
#include <cctype>
#include <cfloat>
#include <charconv>
#include <chrono>
#include <climits>
#include <cmath>
#include <complex>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <deque>
#include <forward_list>
#include <functional>
#include <initializer_list>
#include <iomanip>
#include <ios>
#include <iostream>
#include <istream>
#include <iterator>
#include <limits>
#include <list>
#include <map>
#include <memory>
#include <numeric>
#include <optional>
#include <ostream>
#include <queue>
#include <random>
#include <ratio>
#include <set>
#include <sstream>
#include <stack>
#include <string>
#include <string_view>
#include <tuple>
#include <type_traits>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <valarray>
#include <variant>
#include <vector>
#if __cplusplus >= 202002L
#include <compare>
#include <concepts>
#include <numbers>
#include <ranges>
#include <span>
#endif

// GCC's libstdc++ extras
template <class T> constexpr T __gcd(T a, T b) { return std::gcd(a, b); }
constexpr int __lg(unsigned long long x) { return x ? 63 - __builtin_clzll(x) : -1; }
