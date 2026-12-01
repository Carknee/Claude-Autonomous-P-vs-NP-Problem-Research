// brute_circuits.cpp -- independent exhaustive enumeration of small circuits.
//
// Purpose: cross-validate tools/circuit_sat.py with a completely different
// method (no SAT, no shared code).  Enumerates every circuit of at most S
// normal, non-degenerate gates over basis B2 or U2 on n inputs and records,
// for every normalised function g (g(0)=0), the least number of gates of a
// circuit having g at some gate.
//
// Prunings (both sound for *minimum* size):
//  (1) a gate computing a function already present among the nodes (or the
//      constant 0) is skipped: it can always be replaced by the earlier node.
//  (2) canonical topological order: if gate i+1 does not read gate i then
//      (j_i,k_i,op_i) < (j_{i+1},k_{i+1},op_{i+1}) lexicographically.  Proof of
//      soundness: order the gates greedily, always placing the available gate
//      with lexicographically least (j,k,op); a later gate not reading the
//      previous one was available at the previous step with identical labels,
//      so its label is >= the label chosen there.  Strictness: equal labels
//      would mean two gates with the same inputs and the same operation, i.e.
//      two nodes computing the same function, which pruning (1) excludes (a
//      minimum circuit never contains two equal node functions).  The greedy
//      order exists for every circuit, hence every minimum circuit is
//      enumerated in at least one canonical order.
//
// Output: lines "g size" for every g with size <= S (hex truth table).
//
// Usage: brute_circuits n S basis(B2|U2)
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <string>

static int n, S, NOPS;
static uint32_t M;
static std::vector<uint8_t> best;
static uint32_t nodes[64];
static int pj[64], pk[64], pop[64];

static inline uint32_t apply(int op, uint32_t a, uint32_t b) {
    switch (op) {
        case 0: return a & b;            // AND
        case 1: return a & ~b & M;       // a AND NOT b
        case 2: return ~a & b & M;       // NOT a AND b
        case 3: return a | b;            // OR
        default: return a ^ b;           // XOR (B2 only)
    }
}

static void dfs(int g) {  // g = number of gates placed so far
    int cnt = n + g;
    int prevnode = cnt - 1;  // index of previous gate (if g>0)
    for (int j = 0; j < cnt; j++)
        for (int k = j + 1; k < cnt; k++)
            for (int op = 0; op < NOPS; op++) {
                if (g > 0 && j != prevnode && k != prevnode) {
                    int pj_ = pj[g - 1], pk_ = pk[g - 1], po_ = pop[g - 1];
                    bool greater = (j > pj_) || (j == pj_ && k > pk_) || (j == pj_ && k == pk_ && op > po_);
                    if (!greater) continue;
                }
                uint32_t v = apply(op, nodes[j], nodes[k]);
                if (v == 0) continue;
                bool dup = false;
                for (int t = 0; t < cnt; t++) if (nodes[t] == v) { dup = true; break; }
                if (dup) continue;
                if (best[v] > g + 1) best[v] = g + 1;
                if (g + 1 < S) {
                    nodes[cnt] = v; pj[g] = j; pk[g] = k; pop[g] = op;
                    dfs(g + 1);
                }
            }
}

int main(int argc, char** argv) {
    if (argc < 4) { fprintf(stderr, "usage: %s n S B2|U2\n", argv[0]); return 1; }
    n = atoi(argv[1]); S = atoi(argv[2]);
    NOPS = (std::string(argv[3]) == "B2") ? 5 : 4;
    M = (n == 5) ? 0xFFFFFFFFu : ((1u << (1u << n)) - 1u);
    best.assign((size_t)1 << (1 << n), 255);
    for (int i = 0; i < n; i++) {
        uint32_t tt = 0;
        for (int t = 0; t < (1 << n); t++) if ((t >> i) & 1) tt |= 1u << t;
        nodes[i] = tt; best[tt] = 0;
    }
    best[0] = 0;
    dfs(0);
    for (size_t v = 0; v < best.size(); v++)
        if (best[v] != 255) printf("%zx %d\n", v, best[v]);
    return 0;
}
