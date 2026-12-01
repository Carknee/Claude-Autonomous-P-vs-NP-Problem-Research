// size_closure.cpp -- De Morgan formula leaf-size L(f) for ALL functions on
// n <= 4 variables, by dynamic programming over sizes (no SAT):
//   level 1 = literals;  a function first obtained as a&b or a|b with
//   L(a)=i, L(b)=k-i gets L = k.
// Output: "tt_hex L" for every reachable non-constant function.
// Usage: size_closure n
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
int main(int argc, char** argv) {
    int n = atoi(argv[1]);
    if (n < 1 || n > 4) return 1;
    uint32_t NF = 1u << (1u << n), M = NF - 1;
    std::vector<int> L(NF, -1);
    std::vector<std::vector<uint32_t>> lev(64);
    for (int i = 0; i < n; i++) {
        uint32_t tt = 0;
        for (int t = 0; t < (1 << n); t++) if ((t >> i) & 1) tt |= 1u << t;
        for (uint32_t v : {tt, (~tt) & M}) if (L[v] < 0) { L[v] = 1; lev[1].push_back(v); }
    }
    L[0] = 0; L[M] = 0;  // constants excluded from formulas
    size_t reached = 2 + lev[1].size();
    for (int k = 2; k < 64 && reached < NF; k++) {
        for (int i = 1; i <= k / 2; i++) {
            auto& A = lev[i]; auto& B = lev[k - i];
            for (uint32_t a : A) for (uint32_t b : B) {
                uint32_t x = a & b, y = a | b;
                if (L[x] < 0) { L[x] = k; lev[k].push_back(x); reached++; }
                if (L[y] < 0) { L[y] = k; lev[k].push_back(y); reached++; }
            }
        }
    }
    for (uint32_t v = 1; v < M; v++) if (L[v] > 0) printf("%x %d\n", v, L[v]);
    return 0;
}
