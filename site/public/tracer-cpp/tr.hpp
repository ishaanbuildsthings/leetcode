// Included before the user's code (clang -include) by the Tracer tab's C++ mode. lib/cpp-tracer.ts rewrites each
// traced function to start with `_TrFrame _trf(k, "name", _tr::args(params...));` and to `return _trf.ret(value);`.
// Every call is written to file descriptor 3, one line each, which the page reads:
//   B id parent fn args step case generation      (a call starts)
//   E id step result                              (it returns)
//   C case call result                            (LeetCode: one test case's answer)
//   T total                                       (calls made, also past the recording cap)
// Fields are tab-separated; text in them never holds a tab or a newline.
#pragma once
#include <array>
#include <cstdio>
#include <cstring>
#include <deque>
#include <map>
#include <optional>
#include <set>
#include <string>
#include <string_view>
#include <tuple>
#include <type_traits>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>
#include <unistd.h>

namespace _tr {
inline constexpr int MAX_CALLS = 5000;
inline constexpr std::size_t MAX_TEXT = 48;
inline int nextId = 0, step = 0, curCase = 0;
inline long long total = 0;
inline int gen[256];
inline std::vector<int> stk;

inline void emit(const std::string& s) {
  const char* p = s.data();
  std::size_t n = s.size();
  while (n) {
    ssize_t w = ::write(3, p, n);
    if (w <= 0) return;
    p += w;
    n -= (std::size_t)w;
  }
}

inline std::string clean(std::string s, std::size_t cap = MAX_TEXT) {
  for (char& c : s)
    if (c == '\t' || c == '\n' || c == '\r') c = ' ';
  if (s.size() > cap) s = s.substr(0, cap - 3) + "...";
  return s;
}

template <class T, class = void> struct has_val : std::false_type {};
template <class T> struct has_val<T, std::void_t<decltype(std::declval<T&>().val)>> : std::true_type {};
template <class T, class = void> struct has_idx : std::false_type {};
template <class T> struct has_idx<T, std::void_t<decltype(std::declval<T&>()._i)>> : std::true_type {};
template <class T, class = void> struct is_range : std::false_type {};
template <class T>
struct is_range<T, std::void_t<decltype(std::begin(std::declval<const T&>())), decltype(std::end(std::declval<const T&>()))>>
    : std::true_type {};
template <class T> struct is_pair : std::false_type {};
template <class A, class B> struct is_pair<std::pair<A, B>> : std::true_type {};
template <class T> struct is_tuple : std::false_type {};
template <class... A> struct is_tuple<std::tuple<A...>> : std::true_type {};
template <class T> struct is_optional : std::false_type {};
template <class A> struct is_optional<std::optional<A>> : std::true_type {};

inline std::string quote(std::string_view s, char q) {
  std::string out(1, q);
  for (char c : s) {
    if (c == '\n') out += "\\n";
    else if (c == '\t') out += "\\t";
    else if (c == q || c == '\\') out += '\\', out += c;
    else out += c;
  }
  return out + q;
}

template <class T> std::string str(const T& v);

template <class Tup, std::size_t... I> std::string tuple_str(const Tup& t, std::index_sequence<I...>) {
  std::string out = "(";
  ((out += (I ? ", " : "") + str(std::get<I>(t))), ...);
  return out + ")";
}

template <class T> std::string str(const T& v) {
  using U = std::decay_t<T>;
  if constexpr (std::is_same_v<U, bool>) return v ? "true" : "false";
  else if constexpr (std::is_same_v<U, char>) return quote(std::string_view(&v, 1), '\'');
  else if constexpr (std::is_same_v<U, __int128> || std::is_same_v<U, unsigned __int128>) {
    if (v == 0) return "0";
    bool neg = false;
    unsigned __int128 x;
    if constexpr (std::is_same_v<U, __int128>) {
      neg = v < 0;
      x = neg ? (unsigned __int128)0 - (unsigned __int128)v : (unsigned __int128)v;
    } else x = v;
    std::string s;
    while (x) s += char('0' + int(x % 10)), x /= 10;
    if (neg) s += '-';
    return std::string(s.rbegin(), s.rend());
  } else if constexpr (std::is_integral_v<U>) return std::to_string(v);
  else if constexpr (std::is_enum_v<U>) return std::to_string((long long)v);
  else if constexpr (std::is_floating_point_v<U>) {
    char buf[64];
    std::snprintf(buf, sizeof buf, "%.10g", (double)v);
    return buf;
  } else if constexpr (std::is_same_v<U, std::string> || std::is_same_v<U, std::string_view>) return quote(v, '"');
  else if constexpr (std::is_same_v<U, const char*> || std::is_same_v<U, char*>) return v ? quote(v, '"') : "nullptr";
  else if constexpr (std::is_same_v<U, std::nullptr_t>) return "nullptr";
  else if constexpr (std::is_pointer_v<U>) {
    using P = std::remove_cv_t<std::remove_pointer_t<U>>;
    if (!v) return "nullptr";
    if constexpr (has_val<P>::value) {
      // LeetCode TreeNode / ListNode: the value, and the index in the test case's list so equal values differ
      std::string s = str(v->val);
      if constexpr (has_idx<P>::value)
        if (v->_i >= 0) return "node(" + s + ")#" + std::to_string(v->_i);
      return "node(" + s + ")";
    } else {
      char buf[32];
      std::snprintf(buf, sizeof buf, "%p", (const void*)v);
      return buf;
    }
  } else if constexpr (is_pair<U>::value) return "(" + str(v.first) + ", " + str(v.second) + ")";
  else if constexpr (is_tuple<U>::value) return tuple_str(v, std::make_index_sequence<std::tuple_size_v<U>>{});
  else if constexpr (is_optional<U>::value) return v ? str(*v) : "nullopt";
  else if constexpr (is_range<U>::value) {
    std::string out = "[";
    bool first = true;
    for (const auto& x : v) {
      if (!first) out += ", ";
      first = false;
      out += str(x);
      if (out.size() > 4 * MAX_TEXT) {
        out += ", ...";
        break;
      }
    }
    return out + "]";
  } else return "{...}";
}

inline std::string args() { return ""; }
template <class A, class... R> std::string args(const A& a, const R&... r) {
  std::string s = clean(str(a));
  ((s += ", " + clean(str(r))), ...);
  return s;
}

struct Total {
  ~Total() { emit("T\t" + std::to_string(total) + "\n"); }
};
inline Total totalAtExit;
}  // namespace _tr

struct _TrFrame {
  int id = -1;
  bool done = false, isVoid = false;
  _TrFrame(int def, const char* fn, const std::string& a, bool isVoid_) : isVoid(isVoid_) {
    ++_tr::total;
    if (_tr::nextId < _tr::MAX_CALLS) {
      id = _tr::nextId++;
      int parent = -1;
      for (int i = (int)_tr::stk.size() - 1; i >= 0; --i)
        if (_tr::stk[i] >= 0) {
          parent = _tr::stk[i];
          break;
        }
      _tr::emit("B\t" + std::to_string(id) + "\t" + std::to_string(parent) + "\t" + fn + "\t" + _tr::clean(a, 400) + "\t" +
                std::to_string(_tr::step++) + "\t" + std::to_string(_tr::curCase) + "\t" + std::to_string(_tr::gen[def & 255]) + "\n");
    }
    _tr::stk.push_back(id);
  }
  template <class T> std::decay_t<T> ret(T&& v) {
    if (id >= 0 && !done) {
      done = true;
      _tr::emit("E\t" + std::to_string(id) + "\t" + std::to_string(_tr::step++) + "\t" + _tr::clean(_tr::str(v)) + "\n");
    }
    return std::forward<T>(v);
  }
  ~_TrFrame() {
    _tr::stk.pop_back();
    if (id >= 0 && !done) _tr::emit("E\t" + std::to_string(id) + "\t" + std::to_string(_tr::step++) + (isVoid ? "\tvoid\n" : "\t?\n"));
  }
  _TrFrame(const _TrFrame&) = delete;
  _TrFrame& operator=(const _TrFrame&) = delete;
};
