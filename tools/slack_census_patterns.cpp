// slack_census_patterns.cpp -- NPN classes of Boolean functions with exactly
// K essential variables (K <= 7), D(f) = 4 and L_{<=4}(f) <= 8, by
// enumerating FORMULA PATTERNS instead of all functions (needed for K = 7,
// where a closure over all 7-input functions is too large).
//
// Completeness.  If f has K essential variables and a depth-<=4 formula with
// <= 8 leaves, it also has one that reads exactly its K essential variables,
// with no more leaves and no more depth: if a formula reads an inessential
// variable z, fix z := 0 and propagate constants (f is non-constant, so the
// result is a constant-free formula for f with fewer leaves and depth no
// larger); repeat.  Such a formula has L in [K, 8] leaves (it must read every
// essential variable), and a leaf-minimal one never reads an inessential
// variable, so the least L below is L_{<=4}(f).  Renaming variables in order of first occurrence and
// negating variables so that each first occurrence is positive (both are NPN
// input transformations) turns it into one of the enumerated patterns:
//   ordered binary tree shape with L leaves and depth <= 4  x  gate labels
//   (AND/OR at every internal node)  x  restricted growth string of length L
//   with exactly K blocks  x  polarity of every non-first occurrence.
// So every NPN class of such f contains an enumerated pattern function.
// D(f) = 4 iff the class contains no function of a depth-<=3 pattern (same
// argument with depth 3: a depth-<=3 formula has <= 8 leaves).  L_{<=4}(f) is
// the least L of a depth-4 pattern in the class.
//
// NPN orbit of f: all g(x) = f(pi(x) XOR n) XOR o, enumerated with Heap's
// algorithm over variable permutations (one variable swap per step) and a
// Gray code over input negations (one variable flip per step), on 128-bit
// truth tables (bit t = f(x) with x_i = (t >> i) & 1, as boolfn.py).  The
// canonical form is the lexicographically least (hi, lo) over the orbit.
//
// Output (stdout): one line per class: "<canonical tt hex, 2^K/4 digits> <L> <orbit size>".
// Usage: slack_census_patterns K        (validated: K = 5, 6 reproduce the
//        closure-based censuses slack5_census.cpp / slack_census64.cpp)
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;

struct TT {
    uint64_t lo, hi;
    bool operator==(const TT& o) const { return lo == o.lo && hi == o.hi; }
    bool operator<(const TT& o) const { return hi != o.hi ? hi < o.hi : lo < o.lo; }
};
struct TTHash {
    size_t operator()(const TT& t) const {
        uint64_t h = t.lo * 0x9E3779B97F4A7C15ULL ^ (t.hi + 0x632BE59BD9B4E019ULL + (t.lo << 6));
        return (size_t)(h ^ (h >> 29));
    }
};
static int K, P;            // variables, points (2^K)
static TT FULL;

static TT tand(TT a, TT b) { return {a.lo & b.lo, a.hi & b.hi}; }
static TT tor(TT a, TT b) { return {a.lo | b.lo, a.hi | b.hi}; }
static TT tnot(TT a) { return {~a.lo & FULL.lo, ~a.hi & FULL.hi}; }
static bool bit(const TT& t, int x) { return x < 64 ? (t.lo >> x) & 1 : (t.hi >> (x - 64)) & 1; }
static void setbit(TT& t, int x) { if (x < 64) t.lo |= 1ULL << x; else t.hi |= 1ULL << (x - 64); }

static TT var_tt(int i) {
    TT t{0, 0};
    for (int x = 0; x < P; x++) if ((x >> i) & 1) setbit(t, x);
    return t;
}
static const uint64_t M[6] = {0x5555555555555555ULL, 0x3333333333333333ULL, 0x0F0F0F0F0F0F0F0FULL,
                              0x00FF00FF00FF00FFULL, 0x0000FFFF0000FFFFULL, 0x00000000FFFFFFFFULL};
// negate input variable i: g(x) = f(x XOR e_i)
static TT flip(TT t, int i) {
    if (i == 6) return {t.hi, t.lo};
    int s = 1 << i;
    auto f = [&](uint64_t w) { return ((w & M[i]) << s) | ((w >> s) & M[i]); };
    TT r{f(t.lo), f(t.hi)};
    return {r.lo & FULL.lo, r.hi & FULL.hi};
}
// swap input variables i < j: g(x) = f(x with bits i, j exchanged)  (generic, per point)
static TT swapv(const TT& t, int i, int j) {
    TT r{0, 0};
    for (int x = 0; x < P; x++) {
        int bi = (x >> i) & 1, bj = (x >> j) & 1;
        int y = x;
        if (bi != bj) y ^= (1 << i) | (1 << j);
        if (bit(t, y)) setbit(r, x);
    }
    return r;
}
static bool essential(const TT& t, int i) { return !(flip(t, i) == t); }

// ---------------- pattern enumeration ----------------
struct Node { int l, r; };   // internal: children indices; leaf: l = -1, r = leaf slot
static vector<vector<Node>> shapes;   // each shape: node list, root = 0; leaves numbered left to right
static void gen_shapes(int L, int d, function<void(vector<Node>&)> emit) {
    // build ordered binary trees with L leaves and depth <= d, as node lists
    function<void(int, int, vector<Node>&, int, function<void()>)> build;
    // simpler recursive construction returning lists of trees as nested vectors
    (void)build;
    struct T { vector<Node> nodes; };
    function<vector<T>(int, int)> rec = [&](int L, int d) -> vector<T> {
        vector<T> out;
        if (L == 1) { T t; t.nodes.push_back({-1, 0}); out.push_back(t); return out; }
        if (d == 0) return out;
        for (int L1 = 1; L1 < L; L1++) {
            vector<T> A = rec(L1, d - 1), B = rec(L - L1, d - 1);
            for (auto& a : A) for (auto& b : B) {
                T t; t.nodes.push_back({1, 1 + (int)a.nodes.size()});
                int off = 1, leafoff = 0;
                for (auto n : a.nodes) { if (n.l >= 0) n = {n.l + off, n.r + off}; t.nodes.push_back(n); }
                int la = 0; for (auto& n : a.nodes) if (n.l < 0) la++;
                off = 1 + (int)a.nodes.size(); leafoff = la;
                for (auto n : b.nodes) { if (n.l >= 0) n = {n.l + off, n.r + off}; else n.r += leafoff; t.nodes.push_back(n); }
                out.push_back(t);
            }
        }
        return out;
    };
    for (auto& t : rec(L, d)) emit(t.nodes);
}

static void rgs(int L, int K, vector<int>& cur, int mx, vector<vector<int>>& out) {
    if ((int)cur.size() == L) { if (mx == K) out.push_back(cur); return; }
    if (K - mx > L - (int)cur.size()) return;
    for (int v = 0; v <= mx && v < K; v++) { cur.push_back(v); rgs(L, K, cur, max(mx, v + 1), out); cur.pop_back(); }
}

// enumerate all pattern functions with depth <= d, L in [K, Lmax]; callback(tt, L)
static void enumerate(int d, int Lmax, function<void(const TT&, int)> cb) {
    vector<TT> vars(K);
    for (int i = 0; i < K; i++) vars[i] = var_tt(i);
    for (int L = K; L <= Lmax; L++) {
        vector<vector<int>> labs; vector<int> cur; rgs(L, K, cur, 0, labs);
        gen_shapes(L, d, [&](vector<Node>& nodes) {
            int nint = 0; for (auto& n : nodes) if (n.l >= 0) nint++;
            vector<int> internal; for (int v = 0; v < (int)nodes.size(); v++) if (nodes[v].l >= 0) internal.push_back(v);
            for (auto& lab : labs) {
                // non-first occurrences get a polarity bit
                vector<int> later; vector<bool> seen(K, false);
                for (int p = 0; p < L; p++) { if (seen[lab[p]]) later.push_back(p); seen[lab[p]] = true; }
                for (int pol = 0; pol < (1 << later.size()); pol++) {
                    vector<TT> leafv(L);
                    for (int p = 0; p < L; p++) leafv[p] = vars[lab[p]];
                    for (size_t q = 0; q < later.size(); q++) if ((pol >> q) & 1) leafv[later[q]] = tnot(leafv[later[q]]);
                    for (int gates = 0; gates < (1 << nint); gates++) {
                        vector<TT> val(nodes.size());
                        for (int v = (int)nodes.size() - 1; v >= 0; v--) {
                            const Node& n = nodes[v];
                            if (n.l < 0) { val[v] = leafv[n.r]; continue; }
                            int gi = (int)(lower_bound(internal.begin(), internal.end(), v) - internal.begin());
                            val[v] = ((gates >> gi) & 1) ? tand(val[n.l], val[n.r]) : tor(val[n.l], val[n.r]);
                        }
                        cb(val[0], L);
                    }
                }
            }
        });
    }
}

int main(int argc, char** argv) {
    K = argc > 1 ? atoi(argv[1]) : 7;
    if (K < 2 || K > 7) { fprintf(stderr, "K must be in 2..7\n"); return 2; }
    P = 1 << K;
    FULL = {P >= 64 ? ~0ULL : ((1ULL << P) - 1), P == 128 ? ~0ULL : 0ULL};
    unordered_map<TT, int, TTHash> cand;      // depth-4 pattern functions with full support -> min L
    unordered_set<TT, TTHash> d3;             // depth-3 pattern functions (any support)
    long npat = 0;
    enumerate(4, 8, [&](const TT& t, int L) {
        npat++;
        for (int i = 0; i < K; i++) if (!essential(t, i)) return;
        auto it = cand.find(t);
        if (it == cand.end() || it->second > L) cand[t] = L;
    });
    enumerate(3, 8, [&](const TT& t, int) { d3.insert(t); });
    fprintf(stderr, "K=%d: %ld depth-4 patterns, %zu distinct full-support functions; %zu depth-3 pattern functions\n",
            K, npat, cand.size(), d3.size());
    // orbit enumeration
    vector<int> perm(K);
    unordered_set<TT, TTHash> visited;
    long classes = 0, excluded_d3 = 0;
    vector<pair<TT, pair<int, long>>> out;
    for (auto& kv : cand) {
        if (visited.count(kv.first)) continue;
        TT f = kv.first;
        // orbit: Heap's algorithm over permutations; for each, Gray code over negations; both output polarities
        TT canon = f; bool has_d3 = false; int minL = 99;
        unordered_set<TT, TTHash> orbit;
        vector<int> c(K, 0);
        TT cur = f;
        auto visit_perm = [&](TT base) {
            TT g = base;
            for (int k = 0; k < (1 << K); k++) {
                if (k) { int i = __builtin_ctz(k); g = flip(g, i); }
                for (int o = 0; o < 2; o++) {
                    TT h = o ? tnot(g) : g;
                    if (!orbit.insert(h).second) continue;
                    if (h < canon) canon = h;
                    if (d3.count(h)) has_d3 = true;
                    auto it = cand.find(h);
                    if (it != cand.end()) { minL = min(minL, it->second); visited.insert(h); }
                }
            }
        };
        visit_perm(cur);
        int i = 0;
        while (i < K) {          // Heap's algorithm (iterative)
            if (c[i] < i) {
                int a = (i % 2 == 0) ? 0 : c[i];
                cur = swapv(cur, min(a, i), max(a, i));
                visit_perm(cur);
                c[i]++; i = 0;
            } else { c[i] = 0; i++; }
        }
        if (has_d3) { excluded_d3++; continue; }
        out.push_back({canon, {minL, (long)orbit.size()}});
        classes++;
    }
    sort(out.begin(), out.end(), [](const pair<TT, pair<int, long>>& a, const pair<TT, pair<int, long>>& b) { return a.first < b.first; });
    for (auto& e : out) {
        if (P == 128) printf("%016llx%016llx %d %ld\n", (unsigned long long)e.first.hi, (unsigned long long)e.first.lo, e.second.first, e.second.second);
        else printf("%0*llx %d %ld\n", P / 4, (unsigned long long)e.first.lo, e.second.first, e.second.second);
    }
    fprintf(stderr, "NPN classes with D = 4: %ld (classes excluded because D <= 3: %ld)\n", classes, excluded_d3);
    return 0;
}
