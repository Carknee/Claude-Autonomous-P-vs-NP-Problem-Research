// depth_closure.cpp -- independent computation of De Morgan formula depth D(f)
// for ALL functions on n <= 4 variables, by closure (no SAT, no shared code):
//   F_0 = { x_i, ~x_i },   F_{d+1} = F_d  U  { a&b, a|b : a, b in F_d }.
// D(f) = least d with f in F_d.  (Formulas of depth <= d+1 have root AND/OR
// with two subformulas of depth <= d; F_d is closed under padding since a&a=a.)
// Output: "tt_hex depth" for every reachable function.  The constants 0 and 1
// also appear (as x & ~x, x | ~x at depth 1); they are not De Morgan formulas
// in our convention and callers must ignore them.
// Usage: depth_closure n
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
int main(int argc, char** argv) {
    int n = atoi(argv[1]);
    if (n < 1 || n > 4) { fprintf(stderr, "n must be 1..4\n"); return 1; }
    uint32_t NF = 1u << (1u << n);
    uint32_t M = NF - 1;
    std::vector<int> D(NF, -1);
    std::vector<uint32_t> cur;
    for (int i = 0; i < n; i++) {
        uint32_t tt = 0;
        for (int t = 0; t < (1 << n); t++) if ((t >> i) & 1) tt |= 1u << t;
        for (uint32_t v : {tt, (~tt) & M}) if (D[v] < 0) { D[v] = 0; cur.push_back(v); }
    }
    for (int d = 1; d < 32; d++) {
        std::vector<uint32_t> add;
        for (size_t a = 0; a < cur.size(); a++)
            for (size_t b = a; b < cur.size(); b++) {
                uint32_t x = cur[a] & cur[b], y = cur[a] | cur[b];
                if (D[x] < 0) { D[x] = d; add.push_back(x); }
                if (D[y] < 0) { D[y] = d; add.push_back(y); }
            }
        if (add.empty()) break;
        for (uint32_t v : add) cur.push_back(v);
    }
    for (uint32_t v = 0; v < NF; v++) if (D[v] >= 0) printf("%x %d\n", v, D[v]);
    return 0;
}
