#pragma once
// What LeetCode's C++ runner gives a solution (every header, using namespace std, TreeNode, ListNode),
// plus reading one test from stdin and printing the answer the way LeetCode shows it. cph-cpp includes this
// in front of a LeetCode file and adds a main() that calls the method.
#include <bits/stdc++.h>
using namespace std;

struct TreeNode {
    int val;
    TreeNode *left, *right;
    TreeNode() : val(0), left(nullptr), right(nullptr) {}
    TreeNode(int x) : val(x), left(nullptr), right(nullptr) {}
    TreeNode(int x, TreeNode* left, TreeNode* right) : val(x), left(left), right(right) {}
};

struct ListNode {
    int val;
    ListNode* next;
    ListNode() : val(0), next(nullptr) {}
    ListNode(int x) : val(x), next(nullptr) {}
    ListNode(int x, ListNode* next) : val(x), next(next) {}
};

namespace lc {
// ---- reading one value (JSON, with null) ----
struct Reader {
    const string& s;
    size_t i = 0;
    void space() {
        while (i < s.size() && isspace((unsigned char)s[i])) i++;
    }
    bool null() {
        space();
        if (s.compare(i, 4, "null") == 0) return i += 4, true;
        return false;
    }
    string word() {  // a number, true or false
        space();
        size_t j = i;
        while (j < s.size() && (isalnum((unsigned char)s[j]) || s[j] == '-' || s[j] == '+' || s[j] == '.')) j++;
        string w = s.substr(i, j - i);
        i = j;
        return w;
    }
    string text() {  // a "string", escapes and all
        space();
        if (s[i] != '"') throw runtime_error("expected a \"string\" in: " + s);
        string out;
        for (i++; i < s.size() && s[i] != '"'; i++) {
            if (s[i] == '\\' && i + 1 < s.size()) {
                char c = s[++i];
                out += c == 'n' ? '\n' : c == 't' ? '\t' : c;
            } else out += s[i];
        }
        i++;
        return out;
    }
    template <class F> void items(F each) {  // [a, b, ...]
        space();
        if (s[i] != '[') throw runtime_error("expected a [list] in: " + s);
        i++, space();
        if (s[i] == ']') return void(i++);
        for (;;) {
            each();
            space();
            if (s[i] == ',') i++;
            else if (s[i] == ']') return void(i++);
            else throw runtime_error("expected , or ] in: " + s);
        }
    }
};

template <class T> struct Read;
template <class T> T read(Reader& r) { return Read<T>::get(r); }
template <class T> struct Read {
    static T get(Reader& r) {
        if constexpr (is_same_v<T, bool>) return r.word() == "true";
        else if constexpr (is_integral_v<T>) return (T)stoll(r.word());
        else if constexpr (is_floating_point_v<T>) return (T)stod(r.word());
        else static_assert(sizeof(T) == 0, "this argument type isn't supported");
    }
};
template <> struct Read<char> {
    static char get(Reader& r) { return r.text()[0]; }
};
template <> struct Read<string> {
    static string get(Reader& r) { return r.text(); }
};
template <class T> struct Read<vector<T>> {
    static vector<T> get(Reader& r) {
        vector<T> out;
        r.items([&] { out.push_back(read<T>(r)); });
        return out;
    }
};
template <> struct Read<TreeNode*> {  // level order: each real node takes the next two values as its children
    static TreeNode* get(Reader& r) {
        if (r.null()) return nullptr;
        vector<TreeNode*> nodes;
        r.items([&] { nodes.push_back(r.null() ? nullptr : new TreeNode(stoi(r.word()))); });
        if (nodes.empty() || !nodes[0]) return nullptr;
        size_t k = 1;
        deque<TreeNode*> queue = {nodes[0]};
        while (!queue.empty() && k < nodes.size()) {
            TreeNode* cur = queue.front();
            queue.pop_front();
            for (TreeNode** side : {&cur->left, &cur->right})
                if (k < nodes.size()) {
                    *side = nodes[k++];
                    if (*side) queue.push_back(*side);
                }
        }
        return nodes[0];
    }
};
template <> struct Read<ListNode*> {
    static ListNode* get(Reader& r) {
        if (r.null()) return nullptr;
        vector<int> vals;
        r.items([&] { vals.push_back(stoi(r.word())); });
        ListNode* head = nullptr;
        for (int k = (int)vals.size() - 1; k >= 0; k--) head = new ListNode(vals[k], head);
        return head;
    }
};

template <class T> T value(const string& line) {
    Reader r{line};
    return read<T>(r);
}

// ---- printing an answer ----
template <class T> string show(const T& x);
inline string show(TreeNode* t) {
    vector<TreeNode*> order = {t};
    for (size_t k = 0; k < order.size(); k++)
        if (order[k]) order.push_back(order[k]->left), order.push_back(order[k]->right);
    while (!order.empty() && !order.back()) order.pop_back();
    string s = "[";
    for (size_t k = 0; k < order.size(); k++) s += (k ? "," : "") + (order[k] ? to_string(order[k]->val) : string("null"));
    return s + "]";
}
inline string show(ListNode* l) {
    string s = "[";
    for (int n = 0; l && n < 100000; l = l->next, n++) s += (n ? "," : "") + to_string(l->val);
    return s + "]";
}
template <class T> string show(const T& x) {
    if constexpr (is_same_v<T, bool>) return x ? "true" : "false";
    else if constexpr (is_same_v<T, char>) return string("\"") + x + "\"";
    else if constexpr (is_same_v<T, string>) return "\"" + x + "\"";
    else if constexpr (is_floating_point_v<T>) {
        char buf[64];
        snprintf(buf, sizeof buf, "%.5f", (double)x);
        return buf;
    } else if constexpr (is_same_v<T, TreeNode*> || is_same_v<T, ListNode*>) return show((T)x);
    else if constexpr (is_arithmetic_v<T>) return to_string(x);
    else {
        string s = "[";
        bool first = true;
        for (const auto& v : x) s += (first ? "" : ",") + show(v), first = false;
        return s + "]";
    }
}

// the test: one line per argument
inline vector<string> lines() {
    vector<string> out;
    string line;
    while (getline(cin, line))
        if (line.find_first_not_of(" \t\r") != string::npos) out.push_back(line);
    return out;
}
}  // namespace lc
