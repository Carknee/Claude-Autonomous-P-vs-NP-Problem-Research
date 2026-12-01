// size_depth_closure.cpp -- for ALL functions f on n <= 4 variables and every
// depth bound d, compute
//     L_d(f) = minimum number of leaves of a De Morgan formula of depth <= d
//              computing f   (infinity if D(f) > d).
// Recursion: L_0 = 1 on literals; L_d(f) = min( L_{d-1}(f),
//            min_{f = a op b, op in {AND,OR}} L_{d-1}(a) + L_{d-1}(b) ).
// Correct because a depth-<=d formula is a literal or (phi op psi) with
// phi, psi of depth <= d-1, and leaf count is additive.
// Cross-checks built in: the first finite d equals D(f) (depth_closure) and
// L_d(f) for large d equals L(f) (size_closure).
// Output: "tt_hex D(f) L_D(f) L_{D+1}(f) ... L_maxd(f)" for non-constant f.
// Usage: size_depth_closure n maxd
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <algorithm>
int main(int argc, char** argv) {
    int n = atoi(argv[1]), maxd = atoi(argv[2]);
    if (n < 1 || n > 4) return 1;
    uint32_t NF = 1u << (1u << n), M = NF - 1;
    const int INF = 1 << 20;
    std::vector<std::vector<int>> L(maxd + 1, std::vector<int>(NF, INF));
    for (int i = 0; i < n; i++) {
        uint32_t tt = 0;
        for (int t = 0; t < (1 << n); t++) if ((t >> i) & 1) tt |= 1u << t;
        L[0][tt] = 1; L[0][(~tt) & M] = 1;
    }
    for (int d = 1; d <= maxd; d++) {
        L[d] = L[d - 1];
        std::vector<uint32_t> R;
        for (uint32_t v = 0; v < NF; v++) if (L[d - 1][v] < INF) R.push_back(v);
        for (size_t i = 0; i < R.size(); i++) {
            uint32_t a = R[i]; int la = L[d - 1][a];
            for (size_t j = i; j < R.size(); j++) {
                uint32_t b = R[j]; int s = la + L[d - 1][b];
                uint32_t x = a & b, y = a | b;
                if (s < L[d][x]) L[d][x] = s;
                if (s < L[d][y]) L[d][y] = s;
            }
        }
    }
    for (uint32_t v = 1; v < M; v++) {
        int D = -1;
        for (int d = 0; d <= maxd; d++) if (L[d][v] < INF) { D = d; break; }
        if (D < 0) continue;
        printf("%x %d", v, D);
        for (int d = D; d <= maxd; d++) printf(" %d", L[d][v]);
        printf("\n");
    }
    return 0;
}
