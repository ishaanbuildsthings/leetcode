// Included (clang -include, after _tr.hpp) by the Generic seg tree visualizer tab's C++ mode, which also defines SEG_VIZ.
// The generic seg trees' debug versions then call segVizStep at every node a call visits and segVizOp after every
// operation (see their _trace / _show). Each becomes one line on file descriptor 3, which the page reads:
//   V  tree  name  kind  node  tl  tr  case  what  picture
//       tree: a number per tree; kind: s (a node visit) or o (an operation finished); case: the LeetCode test case;
//       picture: the tree as JSON ({"nodes": [...], "elems": [...]}), or = when it is the same as this tree's last one
//   R  tree  l  r  kind  value   the raw values your code passed (the tree itself only keeps Nodes), before the
//       steps they apply to: kind b (build: values for l..r, split by \x1f), s (pointAssign: one value), u (rangeUpdate:
//       these raw values are now unknown, a tag only says what happens to Nodes)
//   K  tree  check   after an operation's V line: the brute-force check (SegVizBrute) as JSON, {"n": nodes checked,
//       "bad": [[node, want, got]] (the first few), "q": [want, got] for a rangeQuery's answer or null, "err": null}
//   X  why     recording stopped early (too big, too many steps); the program stops there
//   F  what    the program threw (the browser build has no exceptions, so a throw ends it)
// Fields are tab-separated; text in them never holds a tab or a newline.
#pragma once
#include <bits/stdc++.h>

namespace _segviz {
inline constexpr int MAX_EVENTS = 4000;
inline constexpr long long MAX_ELEMENTS = 64;  // a 4n tree draws up to this many elements
inline constexpr long long MAX_NODES = 400;    // a dynamic tree draws up to this many nodes made
inline constexpr std::size_t MAX_TEXT = 60;
inline int events = 0;
inline std::map<std::pair<const void*, int>, int> ids;  // (tree's address, test case) -> tree number
inline std::map<int, std::string> lastPicture;
inline int nextTree = 0;
inline std::map<std::pair<const void*, int>, std::string> pendingBuild;  // a build's raw values, until its tree number exists

template <class T>
inline std::string rawText(const T& x) {
  if constexpr (std::is_same_v<T, char>) return std::string(1, x);
  else if constexpr (std::is_same_v<T, bool>) return x ? "true" : "false";
  else if constexpr (requires(std::ostream& o) { o << x; }) {
    std::ostringstream o;
    o << x;
    std::string s = o.str();
    for (char& c : s)
      if (c == '\t' || c == '\n' || c == '\r' || c == '\x1f') c = ' ';
    return s.size() > MAX_TEXT ? s.substr(0, MAX_TEXT - 3) + "..." : s;
  } else return "?";
}

[[noreturn]] inline void stop(const std::string& line) {
  _tr::emit(line);
  std::cout.flush();
  std::fflush(stdout);
  std::exit(0);
}

inline int treeId(const void* self, bool built) {
  auto key = std::make_pair(self, _tr::curCase);
  auto it = ids.find(key);
  if (it == ids.end() || built) return ids[key] = nextTree++;  // built: a new tree, even at an old one's address
  return it->second;
}

template <class F>
inline void event(const void* self, const char* name, long long size, char kind, int nodeI, long long tl, long long tr,
                  const std::string& what, F&& picture) {
  bool dynamic = std::strstr(name, "Dynamic") != nullptr;
  if (!dynamic && size > MAX_ELEMENTS)
    stop("X\tStopped: a " + std::string(name) + " with " + std::to_string(size) + " elements. The visualizer draws trees of up to " +
         std::to_string(MAX_ELEMENTS) + " elements, so try a smaller input.\n");
  if (dynamic && size > MAX_NODES)
    stop("X\tStopped: the " + std::string(name) + " has made over " + std::to_string(MAX_NODES) +
         " nodes. The visualizer draws up to " + std::to_string(MAX_NODES) + ", so try fewer operations or a smaller lo..hi.\n");
  if (events >= MAX_EVENTS)
    stop("X\tStopped after " + std::to_string(MAX_EVENTS) + " steps. The visualizer shows the first " + std::to_string(MAX_EVENTS) +
         ", so try fewer operations.\n");
  events++;
  bool built = kind == 'o' && what == "build";
  int id = treeId(self, built);
  if (built) {
    auto it = pendingBuild.find({self, _tr::curCase});
    if (it != pendingBuild.end()) {
      _tr::emit("R\t" + std::to_string(id) + "\t" + it->second + "\n");
      pendingBuild.erase(it);
    }
  }
  std::string pic = picture();
  std::string& last = lastPicture[id];
  std::string shown = pic == last ? "=" : pic;
  last = pic;
  _tr::emit("V\t" + std::to_string(id) + "\t" + name + "\t" + kind + "\t" + std::to_string(nodeI) + "\t" + std::to_string(tl) + "\t" +
            std::to_string(tr) + "\t" + std::to_string(_tr::curCase) + "\t" + _tr::clean(what, 300) + "\t" + shown + "\n");
}

inline int rawTree(const void* self) {
  auto it = ids.find({self, _tr::curCase});
  return it == ids.end() ? -1 : it->second;
}
}  // namespace _segviz

template <class V>
inline void segVizRawBuild(const void* self, const V& a) {
  if ((long long)a.size() > _segviz::MAX_ELEMENTS || a.empty()) return;  // (too big: it stops at the build anyway)
  std::string vals;
  for (std::size_t i = 0; i < a.size(); i++) vals += (i ? "\x1f" : "") + _segviz::rawText(a[i]);
  _segviz::pendingBuild[{self, _tr::curCase}] = "0\t" + std::to_string(a.size() - 1) + "\tb\t" + vals;
}

template <class I, class T>
inline void segVizRawSet(const void* self, I i, const T& v) {
  int id = _segviz::rawTree(self);
  if (id >= 0) _tr::emit("R\t" + std::to_string(id) + "\t" + std::to_string(i) + "\t" + std::to_string(i) + "\ts\t" + _segviz::rawText(v) + "\n");
}

template <class I>
inline void segVizRawUnknown(const void* self, I l, I r) {
  int id = _segviz::rawTree(self);
  if (id >= 0) _tr::emit("R\t" + std::to_string(id) + "\t" + std::to_string(l) + "\t" + std::to_string(r) + "\tu\t\n");
}

namespace _segviz {
struct Thrower {
  template <class E>
  [[noreturn]] void operator=(const E& e) {
    std::string what = "an exception";
    if constexpr (requires { e.what(); }) what = e.what();
    stop("F\t" + _tr::clean(what, 300) + "\n");
  }
};
}  // namespace _segviz

// a Node / Tag shown as a JSON string (cut to 60 characters)
inline std::string segVizQ(std::string s) {
  if (s.size() > _segviz::MAX_TEXT) s = s.substr(0, _segviz::MAX_TEXT - 3) + "...";
  std::string out = "\"";
  for (unsigned char c : s) {
    if (c == '"' || c == '\\') out += '\\', out += (char)c;
    else if (c < 0x20) {
      char buf[8];
      std::snprintf(buf, sizeof buf, "\\u%04x", c);
      out += buf;
    } else out += (char)c;
  }
  return out + "\"";
}

template <class F>
inline void segVizStep(const void* self, const char* name, long long size, int nodeI, long long tl, long long tr,
                       const std::string& what, F&& picture) {
  _segviz::event(self, name, size, 's', nodeI, tl, tr, what, picture);
}

template <class F, class C>
inline void segVizOp(const void* self, const char* name, long long size, const std::string& op, F&& picture, C&& check) {
  _segviz::event(self, name, size, 'o', 0, 0, 0, op, picture);
  std::string chk = check();
  if (!chk.empty()) _tr::emit("K\t" + std::to_string(_segviz::rawTree(self)) + "\t" + chk + "\n");
}

struct SegVizNoTag {};

// The check: a plain copy of the array kept beside a tree, every operation replayed on it with your own functions
// (pointAssign: leaf(val, i); rangeUpdate: the tag added to each element's pending tags, compose(old, newer)). After each
// operation the tree's _vizCheck compares every node with fold(tl, tr), once the tags still waiting in its ancestors are
// applied to it (a lazy node is only behind by those), and a rangeQuery's answer too. The copy is runs [l, r]: one per
// element for 4n trees, merged blanks for dynamic ones (so lo..hi can be huge). Only nodeStr text is compared.
template <class RawVal, class Node, class Tag = SegVizNoTag>
struct SegVizBrute {
  struct Run {
    long long l, r;
    bool isBlank;
    RawVal v;
    bool tagged;
    Tag tag;
  };
  std::function<Node(const RawVal&, long long)> leaf;
  std::function<Node(const Node&, const Node&)> combine;
  std::function<Node(long long, long long)> blank;
  std::function<Node(const Node&, const Tag&)> apply;
  std::function<Tag(const Tag&, const Tag&)> compose;
  std::vector<Run> runs;
  bool on = false, queried = false;
  long long ql = 0, qr = 0;
  std::string qgot;

  SegVizBrute(decltype(leaf) le, decltype(combine) co, decltype(blank) bl = nullptr, decltype(apply) ap = nullptr,
              decltype(compose) cm = nullptr)
      : leaf(le), combine(co), blank(bl), apply(ap), compose(cm) {}

  void initValues(const std::vector<RawVal>& a) {
    runs.clear();
    on = !a.empty() && (long long)a.size() <= _segviz::MAX_ELEMENTS;
    if (on)
      for (std::size_t i = 0; i < a.size(); i++) runs.push_back({(long long)i, (long long)i, false, a[i], false, Tag{}});
  }
  void initBlank(long long lo, long long hi) {
    runs = {{lo, hi, true, RawVal{}, false, Tag{}}};
    on = true;
  }
  std::size_t at(long long x) const {  // the run holding x
    std::size_t lo = 0, hi = runs.size();
    while (hi - lo > 1) {
      std::size_t mid = (lo + hi) / 2;
      (runs[mid].l <= x ? lo : hi) = mid;
    }
    return lo;
  }
  void split(long long x) {  // make a run start at x
    if (runs.empty() || x <= runs.front().l || x > runs.back().r) return;
    std::size_t k = at(x);
    if (runs[k].l == x) return;
    Run right = runs[k];
    right.l = x;
    runs[k].r = x - 1;
    runs.insert(runs.begin() + k + 1, right);
  }
  std::pair<std::size_t, std::size_t> span(long long l, long long r) {  // runs[a, b) are exactly l..r
    split(l);
    split(r + 1);
    std::size_t a = at(l), b = a;
    while (b < runs.size() && runs[b].l <= r) b++;
    return {a, b};
  }
  void assign(long long i, const RawVal& v) {
    if (!on) return;
    auto [a, b] = span(i, i);
    runs.erase(runs.begin() + a, runs.begin() + b);
    runs.insert(runs.begin() + a, Run{i, i, false, v, false, Tag{}});
  }
  void update(long long l, long long r, const Tag& tag) {
    if (!on) return;
    auto [a, b] = span(l, r);
    for (std::size_t k = a; k < b; k++) {
      runs[k].tag = runs[k].tagged ? compose(runs[k].tag, tag) : tag;
      runs[k].tagged = true;
    }
  }
  void query(long long l, long long r, const std::string& got) {
    if (on) queried = true, ql = l, qr = r, qgot = got;
  }
  Node fold(long long l, long long r) const {
    std::optional<Node> acc;
    for (std::size_t k = at(l); k < runs.size() && runs[k].l <= r; k++) {
      const Run& run = runs[k];
      long long a = std::max(l, run.l), b = std::min(r, run.r);
      Node node = run.isBlank ? blank(a, b) : leaf(run.v, a);
      if (run.tagged) node = apply(node, run.tag);
      acc = acc ? combine(*acc, node) : node;
    }
    return *acc;
  }
};

// the check's JSON, from the pieces the tree's _vizCheck collected
inline std::string segVizCheckJson(long long checked, const std::string& bad, bool queried, const std::string& want, const std::string& got) {
  return "{\"n\":" + std::to_string(checked) + ",\"bad\":[" + bad + "],\"q\":" +
         (queried ? "[" + segVizQ(want) + "," + segVizQ(got) + "]" : std::string("null")) + ",\"err\":null}";
}

// the browser build has no exceptions: `throw X;` becomes reporting X and ending the program
#define throw _segviz::Thrower{} =
