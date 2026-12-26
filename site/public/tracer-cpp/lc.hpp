// Included (clang -include) before LeetCode-style C++ in the Tracer tab: what LeetCode's own C++ runner provides
// (every standard header, `using namespace std;`, TreeNode, ListNode), plus helpers the generated main() uses.
#pragma once
#include <bits/stdc++.h>
using namespace std;

struct TreeNode {
  int val;
  TreeNode* left;
  TreeNode* right;
  int _i = -1;  // index in the test case's list, so the trace can tell equal values apart
  TreeNode() : val(0), left(nullptr), right(nullptr) {}
  TreeNode(int x) : val(x), left(nullptr), right(nullptr) {}
  TreeNode(int x, TreeNode* left, TreeNode* right) : val(x), left(left), right(right) {}
};

struct ListNode {
  int val;
  ListNode* next;
  int _i = -1;
  ListNode() : val(0), next(nullptr) {}
  ListNode(int x) : val(x), next(nullptr) {}
  ListNode(int x, ListNode* next) : val(x), next(next) {}
};

namespace _lc {
// LeetCode level order: [3,9,20,null,null,15,7]
inline TreeNode* tree(const std::vector<std::optional<int>>& v) {
  if (v.empty() || !v[0]) return nullptr;
  std::vector<TreeNode*> nodes(v.size(), nullptr);
  for (std::size_t i = 0; i < v.size(); ++i)
    if (v[i]) {
      nodes[i] = new TreeNode(*v[i]);
      nodes[i]->_i = (int)i;
    }
  std::size_t k = 1;
  std::queue<TreeNode*> q;
  q.push(nodes[0]);
  while (!q.empty() && k < v.size()) {
    TreeNode* cur = q.front();
    q.pop();
    cur->left = nodes[k++];
    if (cur->left) q.push(cur->left);
    if (k < v.size()) {
      cur->right = nodes[k++];
      if (cur->right) q.push(cur->right);
    }
  }
  return nodes[0];
}

inline ListNode* list(const std::vector<int>& v) {
  ListNode* head = nullptr;
  for (int i = (int)v.size() - 1; i >= 0; --i) {
    head = new ListNode(v[i], head);
    head->_i = i;
  }
  return head;
}

// results printed the way LeetCode shows them
template <class T> std::string show(const T& v);
inline std::string show(TreeNode* t) {
  std::vector<std::string> out;
  std::queue<TreeNode*> q;
  q.push(t);
  while (!q.empty()) {
    TreeNode* c = q.front();
    q.pop();
    out.push_back(c ? std::to_string(c->val) : "null");
    if (c) q.push(c->left), q.push(c->right);
  }
  while (!out.empty() && out.back() == "null") out.pop_back();
  std::string s = "[";
  for (std::size_t i = 0; i < out.size(); ++i) s += (i ? "," : "") + out[i];
  return s + "]";
}
inline std::string show(ListNode* l) {
  std::string s = "[";
  std::set<ListNode*> seen;
  for (bool first = true; l && !seen.count(l); l = l->next, first = false) {
    seen.insert(l);
    s += (first ? "" : ",") + std::to_string(l->val);
  }
  return s + (l ? ",...cycle]" : "]");
}
template <class T> std::string show(const T& v) {
  using U = std::decay_t<T>;
  if constexpr (std::is_same_v<U, bool>) return v ? "true" : "false";
  else if constexpr (std::is_same_v<U, char>) return std::string("\"") + v + "\"";
  else if constexpr (std::is_same_v<U, std::string>) return _tr::quote(v, '"');
  else if constexpr (std::is_floating_point_v<U>) {
    char buf[64];
    std::snprintf(buf, sizeof buf, "%.5f", (double)v);
    return buf;
  } else if constexpr (std::is_same_v<U, TreeNode*> || std::is_same_v<U, ListNode*>) return show((U)v);
  else if constexpr (_tr::is_range<U>::value) {
    std::string s = "[";
    bool first = true;
    for (const auto& x : v) s += (first ? "" : ",") + show(x), first = false;
    return s + "]";
  } else return _tr::str(v);
}
}  // namespace _lc
