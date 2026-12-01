// slack_census64.cpp -- 64-bit variant of slack5_census.cpp (NV <= 6); see that file for the method.
// n = 4 cross-check) Boolean functions f with
//   D(f) = 4  (no depth-<=3 De Morgan formula)  and  L_{<=4}(f) <= 8,
// i.e. the depth-4 functions with depth/size slack (L_{<=D} <= 2^{D-1}),
// restricted to functions depending on all 5 variables; output one line per
// NPN class:  "<canonical tt hex> <L_{<=4}> <orbit size>".
//
// Method (exhaustive, exact):
//   best3[f] = min #leaves of a depth-<=3 formula for f (exact layers by
//   dynamic programming over depth: a depth-<=d formula is a literal or
//   OP(A, B) with A, B depth-<=(d-1); the min leaf count of OP(A,B) given
//   the child functions is best_{d-1}[A] + best_{d-1}[B]).
//   L4[f] = min over f = a OP b of best3[a] + best3[b], kept only when <= 8.
//   D(f) = 4 iff f not in best3 and L4[f] < infinity.
// Truth-table convention: bit t = f(x) with x_i = (t >> i) & 1 (as boolfn.py).
// NPN: input permutations (120) x input negations (32) x output negation (2).
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
typedef uint64_t tt;
#ifndef NV
#define NV 5
#endif
static const int N = NV;
static const int P = 1 << N;   // number of input points
static const tt MASK = (N == 6) ? ~0ULL : ((1ULL << P) - 1);

static tt transform(tt f, const int* perm, int neg_in, int neg_out) {
    // g(x) = f(y) XOR neg_out with y_{perm[i]} = x_i XOR bit i of neg_in
    tt g = 0;
    for (int x = 0; x < P; x++) {
        int y = 0;
        for (int i = 0; i < N; i++) {
            int b = ((x >> i) & 1) ^ ((neg_in >> i) & 1);
            y |= b << perm[i];
        }
        int v = ((f >> y) & 1) ^ neg_out;
        g |= (tt)v << x;
    }
    return g;
}

static bool full_support(tt f) {
    for (int i = 0; i < N; i++) {
        bool dep = false;
        for (int x = 0; x < P && !dep; x++)
            if (!((x >> i) & 1) && (((f >> x) & 1) != ((f >> (x | (1 << i))) & 1))) dep = true;
        if (!dep) return false;
    }
    return true;
}

int main() {
    vector<tt> lit;
    for (int i = 0; i < N; i++) {
        tt t = 0;
        for (int x = 0; x < P; x++) if ((x >> i) & 1) t |= (tt)1 << x;
        lit.push_back(t);
        lit.push_back(~t & MASK);
    }
    unordered_map<tt, int> best;  // depth <= d
    for (tt t : lit) best[t] = 1;
    for (int d = 1; d <= 3; d++) {
        int maxs = 1 << (d - 1);
        vector<vector<tt>> lay(maxs + 1);
        for (auto& kv : best) lay[kv.second].push_back(kv.first);
        unordered_map<tt, int> nb = best;
        for (int s1 = 1; s1 <= maxs; s1++)
            for (int s2 = s1; s2 <= maxs; s2++)
                for (tt a : lay[s1])
                    for (tt b : lay[s2]) {
                        int s = s1 + s2;
                        tt c[2] = {a & b, a | b};
                        for (tt x : c) {
                            auto it = nb.find(x);
                            if (it == nb.end() || it->second > s) nb[x] = s;
                        }
                    }
        best.swap(nb);
    }
    fprintf(stderr, "depth<=3 functions: %zu\n", best.size());
    // depth-4 with <= 8 leaves
    vector<vector<tt>> lay(9);
    for (auto& kv : best) lay[kv.second].push_back(kv.first);
    unordered_map<tt, int> L4;
    for (int s1 = 1; s1 <= 7; s1++)
        for (int s2 = s1; s1 + s2 <= 8; s2++)
            for (tt a : lay[s1])
                for (tt b : lay[s2]) {
                    int s = s1 + s2;
                    tt c[2] = {a & b, a | b};
                    for (tt x : c) {
                        if (best.count(x)) continue;  // depth <= 3: not D = 4
                        auto it = L4.find(x);
                        if (it == L4.end() || it->second > s) L4[x] = s;
                    }
                }
    fprintf(stderr, "D=4 functions with L_<=4 <= 8: %zu\n", L4.size());
    unordered_set<tt> todo;
    for (auto& kv : L4) if (full_support(kv.first)) todo.insert(kv.first);
    fprintf(stderr, "  ... with full support: %zu\n", todo.size());
    vector<int> perm;
    for (int i = 0; i < N; i++) perm.push_back(i);
    vector<vector<int>> perms;
    do perms.push_back(perm); while (next_permutation(perm.begin(), perm.end()));
    long classes = 0;
    while (!todo.empty()) {
        tt f = *todo.begin();
        tt canon = f;
        vector<tt> orbit;
        for (auto& p : perms)
            for (int ni = 0; ni < (1 << N); ni++)
                for (int no = 0; no < 2; no++) {
                    tt g = transform(f, p.data(), ni, no);
                    orbit.push_back(g);
                    canon = min(canon, g);
                }
        sort(orbit.begin(), orbit.end());
        orbit.erase(unique(orbit.begin(), orbit.end()), orbit.end());
        int Lf = L4[f];
        for (tt g : orbit) {
            auto it = L4.find(g);
            if (it == L4.end() || it->second != Lf) {
                fprintf(stderr, "INCONSISTENT orbit for %llx\n", (unsigned long long)f);
                return 2;
            }
            todo.erase(g);
        }
        printf("%0*llx %d %zu\n", P / 4, (unsigned long long)canon, Lf, orbit.size());
        classes++;
    }
    fprintf(stderr, "NPN classes: %ld\n", classes);
    return 0;
}
