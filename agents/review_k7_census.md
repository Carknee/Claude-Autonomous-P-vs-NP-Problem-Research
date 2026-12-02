# Adversarial review: the k = 7 slack census (`results/slack7_census.txt`)

Date: 2026-12-02. Independent reviewer agent (AI). An AI review does not replace review by a human expert.

**What was reviewed** (at commit `946cae0`; the files are unchanged at `21e00a8`)
- `tools/slack_census_patterns.cpp` (sha256 `ed068a03…57b4`): its completeness argument and its code.
- `experiments/krw_composition/results/slack7_census.txt` (sha256 `7d7c7316…b445`, 452 lines).
- `experiments/krw_composition/h1_census.py`, and the parts of `h1_survival.py` (`do_case`, `run`, `anchors`) and `tools/boolfn.py` (`compose`) that it relies on.
- `experiments/krw_composition/results/h1_slack7_census_shard{0,1,2}.json`, as they stood during the review (299 records; the run was still going).
- The "Observation (finiteness for bounded depth)" in `approaches/A2b_H1_and_of_two_copies.md`, only as far as it uses the census.

**Ground rules I followed**
- This report is the only repository file I created. I modified no file, made no commits, and did not touch the running jobs.
- Everything I ran was single-threaded. Runs: the census tool for K = 7 (77 s), K = 6 (20 s) and K = 5 (8 s); my own C checker (27 s, 82 s and 16 s); and three short Python scripts (each a few seconds, the longest under a minute).
- My scratch files are in `/tmp/claude-0/-home-user-Claude-Autonomous-P-vs-NP-Problem-Research/a90cbd0c-7bd0-56b2-b7c2-3ae85779010c/scratchpad/`. The full source of the independent checker is in the appendix, so the checks can be repeated.

## Summary verdict

**I could not break the claim.** I re-derived the census exhaustively with my own code. That code shares nothing with the tool and uses different algorithms. The result:
- **completeness:** `slack7_census.txt` holds exactly one line for every NPN class of 7-variable functions with all 7 variables essential, `D = 4` and `L_{≤4} ≤ 8`;
- **values:** every `L` value and every orbit size is correct;
- **no depth-3 class:** no line has `D ≤ 3`.

The completeness argument in the tool's header is correct, including the `minL` logic: taking the minimum only over members of `cand` is enough. I found no bug in the tool's code. An injected-fault test shows that my checker does detect a missing class, a wrong `L` and a wrong orbit size.

- **Serious findings: none.**
- **Moderate findings: none.**
- **Minor findings: 4.** They are documentation and labelling issues (m1 to m4). None affects the census or the H1 conclusions drawn from it.

| # | Severity | Finding | Evidence / where |
|---|---|---|---|
| m1 | minor | **Status not yet certified.** The k = 7 H1 records carry `"hypothesis_certificates": "certified separately (see results/*_hypotheses.json)"` and `"all_certificates_verified": true`. But no k = 7 hypotheses file exists yet (`ls results | grep hyp` shows only k = 6 and cat11 files). The flag covers only the survival certificate. So for now, `D(g) ≥ 4` and `L_{≤4}(g) ≥ ℓ` rest on uncertified solver assertions in `do_case`, and the honest wording is "uncertified". RESEARCH_STATE.md (row "k = 7 hypotheses: queued") is accurate; the JSON label reads as more than it is. My exhaustive checks (3c, 3e below) agree with both hypotheses for all 452 classes, but they are not certificates. | `h1_census.py` lines 46–47 together with `h1_survival.do_case` (the `--no-hyp-cert` path) |
| m2 | minor | **Stale docstring.** The docstring of `h1_census.py` says that census files come from `slack5_census.cpp` or `slack_census64.cpp` (n ≤ 6). The k = 7 file comes from `slack_census_patterns.cpp`. | `h1_census.py` lines 3–5 |
| m3 | minor | **Stale k = 7 bullet in A2b.** The bullet in the finiteness Observation still says "Not done: exact NPN reduction on 7 variables is much more expensive". The census now exists and the H1 check is running. (The statement "the case of exactly 7 essential variables is **open**" around line 445 is still correct until the H1 run ends.) | `approaches/A2b_H1_and_of_two_copies.md` lines 506–508 |
| m4 | minor | **Dead code and cosmetics in the tool.** `gen_shapes` declares an unused `build` functor (silenced with `(void)build`), and the global `shapes` is never used. The output order (sorted by truth table) differs from the closure tools' files, so a byte-wise `cmp` against `slack5_census.txt` / `slack6_census.txt` fails, although the sorted files are identical. The log already says "identical (sorted)", which is accurate. | `tools/slack_census_patterns.cpp` lines 92–98; my run: `cmp` differs, `diff <(sort …) <(sort …)` is empty |

## 1. The completeness argument (tool header), checked by hand

The four steps of the argument are below. Each one is correct as stated.

1. **Reduction to formulas reading only essential variables.** Fix an inessential `z := 0` and propagate constants. The leaf count goes down, the depth does not go up, and the result is constant-free because `f` is non-constant. For K = 7 this step is never needed:
   - a formula with ≤ 8 leaves that reads an 8th variable must read 8 distinct variables with 8 leaves;
   - such a formula is read-once, so all 8 variables would be essential.
   So every relevant formula reads exactly the 7 essential variables, with `L ∈ {7, 8}`.
2. **Normalisation by NPN.** Rename the variables in order of first occurrence (left-to-right leaf order), then negate variables so that each first occurrence is positive. Both are input NP transformations. The pattern space covers every result:
   - every set partition of the leaf slots into exactly K blocks is a restricted growth string (RGS);
   - the gates and the polarities of non-first occurrences are unconstrained.
   In the code, leaf slots are numbered left to right: the left subtree's slots come first (`leafoff`). The first-occurrence positions are computed in the same slot order (`later`), so the RGS and the polarity bits match the claimed normal form.
3. **Depth-3 exclusion.** Every orbit member has 7 essential variables. A depth-≤3 formula has ≤ 8 leaves, so step 1 applies to it with depth 3. Hence `D(f) ≤ 3` holds iff the orbit contains a depth-3 pattern function (L ∈ {7, 8}, exactly K blocks). The set `d3` contains pattern functions of any support. That is harmless, because only full-support orbit members are looked up in it.
4. **`minL` over `cand` only.** `L_{≤4}` is NPN-invariant: De Morgan duality preserves leaves and depth. The proof has two directions:
   - *`minL ≤ L_{≤4}(f)`.* Take a leaf-minimal depth-4 formula for `f`. It reads no inessential variable, and after normalisation it becomes a pattern with `L_{≤4}(f)` leaves. That pattern computes an orbit member `h` with full support. So `h ∈ cand` with `cand[h] ≤ L_{≤4}(f)`.
   - *`minL ≥ L_{≤4}(f)`.* Every `cand[h]` is the leaf count of a real depth-≤4 formula for an orbit member.

   So `min over orbit ∩ cand = L_{≤4}(f)`. Orbit members outside `cand` cannot have a smaller value, because every leaf-minimal formula normalises into `cand`.

**The `visited` logic.**
- *No class is skipped.* `visited` only ever receives members of the orbit being enumerated, and orbits partition the functions, so a class is skipped only after it has been processed.
- *No class is double-counted, provided each orbit enumeration is complete.* An incomplete enumeration could only double-count a class; it could never drop one. My checks show that every enumeration was complete: every canonical form is the true orbit minimum, and every orbit size equals `|G|/|Stab|` (see 3b).

## 2. Code checks (by reading, then confirmed by the runs in §3)

**The core routines.**
- **Shapes.** `rec(L, d)` gives ordered binary trees of depth ≤ d. Children always have larger node indices than their parent (pre-order), so evaluating in reverse index order is correct. The counts match a hand computation:
  - depth ≤ 4 shapes: s(7) = 44 and s(8) = 69;
  - depth ≤ 3 shapes: s(7) = 4 and s(8) = 1;
  - patterns: 44·2⁶ + 69·2⁷·S(8,7)·2 = 2816 + 494592 = **497408**, which matches the tool's stderr.
- **Gates.** The gate index is the rank of the node among the internal nodes (`lower_bound` on a sorted list), and all `2^nint` labelings are enumerated.
- **`flip(i)`.** It is correct for i < 6 (mask/shift identity). For i = 6, swapping (lo, hi) is exactly `x ↦ x ⊕ e₆` on 128 points. `swapv` is a direct per-point definition. `FULL` is correct for P = 32, 64 and 128.
- **The orbit loop.**
  - The iterative Heap's algorithm is standard: an even `i` swaps (0, i), an odd `i` swaps (c[i], i), and `c[0] < 0` never fires, which is harmless.
  - The Gray code (`flip(ctz(k))`) covers all 2^K negation vectors.
  - Both output polarities are visited.
  - All of this is confirmed empirically: for all 452 classes the tool's `orbit.size()` equals the true orbit size computed by stabiliser counting.

**Output and parsing.**
- **Canonical form and hex output.** The canonical form is the lexicographic minimum of (hi, lo), which is the numeric minimum of the 128-bit truth table. `%016llx%016llx` prints hi then lo. So `int(h, 16)` in `h1_census.py` gives the integer whose bit t is f(x) with x_i = (t>>i)&1, as `boolfn.compose` expects (`sub = (t >> (j*m)) & (2^m−1)`).
- **Parsing checked independently.** My checker parses the same strings into `unsigned __int128` with that bit convention. On that interpretation, every line has full support and a witness formula that evaluates to exactly the line's function (3b).

**Reproduction of the earlier censuses.** I recompiled the tool (`g++ -O2`, gcc 13.3) and ran K = 7, 6 and 5:
- K = 7 output: byte-identical to `slack7_census.txt`.
- K = 6 and K = 5 outputs: identical after sorting to `slack6_census.txt` and `slack5_census.txt`.
- The stderr counts match the repository log.

## 3. Independent cross-checks (my code, `indep7.c`, appendix)

**How the checker differs from the tool.** It shares no code with the tool, and every main step uses a different method:

| Step | My checker | The tool |
|---|---|---|
| Formula enumeration | Interval DP: `F[i][j][d]` is the set of functions of depth-≤d formulas whose leaves, left to right, are exactly `lits[i..j-1]` | Explicit shape and gate lists |
| Variable patterns | Built directly: one read-once sequence, plus 7·8/2·2 = 56 sequences with one repeat | Restricted growth strings |
| Truth tables | Native `unsigned __int128` | Two 64-bit words, with a special case for flipping x₆ |
| Permutations | Lexicographic `next_permutation` | Heap's algorithm |
| Orbit size | `\|G\| / \|Stab\|` | Hash set of orbit members |
| `D ≤ 3` test | Exhaustive search for `h = A op B` with A, B depth ≤ 2 (D2 = 14506 functions; the count was re-derived in Python) | Depth-3 pattern set |
| `L` lower bound | Read-once recognition: finest AND/OR decomposition plus Kraft depth | Pattern enumeration |

**Results of the real run** (`./indep7 results/slack7_census.txt 20000 2`, 82 s):

**(a) Enumeration totals.** My DP found **33782** distinct full-support depth-≤4 pattern functions and **1998** depth-≤3 pattern functions. Both match the tool's stderr. The enumeration method is different; the normalisation idea is the same.

**(b) Per-line checks.** All 452 lines passed every check, with 0 problems:
- The line is strictly sorted.
- It has support exactly {x0..x6}.
- It is canonical: equal to its own orbit minimum.
- Its orbit size equals 1290240/|Stab| and the census value.
- Its `minL` over the orbit ∩ E4 equals the census `L`.
- The orbit does not meet the depth-3 pattern set.
- **An explicit witness formula exists.** I rebuilt the member's formula from the DP and mapped it back through the inverse NPN transform. It evaluates to exactly the census function, has depth ≤ 4, and has exactly the census `L` leaves. Example: `01ab`, L = 8: `(((~x0&(~x1&~x2))|(x0&~x3))&(~x4&(~x5&~x6)))`.
- **Totals.** The orbit sizes sum to **137131008**, the same as the census column. There are 45 lines with L = 7.

**(c) No census line has `D ≤ 3`.** The exhaustive `A op B` test finds no depth-3 formula for any of the 452 lines; the largest candidate list was 3378. Combined with the witness, this gives `D = 4` exactly for every line.

**(d) Completeness.**
- **The 452 census classes:** they cover 28094 of the 33782 E4 functions.
- **The rest:** the remaining E4 functions fall into exactly **64** further classes, the same number as the tool's "excluded because D ≤ 3".
  - Every one of the 64 has a depth-3 pattern member.
  - Every one also has a depth-3 formula found by the independent `A op B` test, with 0 disagreements between the two methods.
- **So no missing class.** No class with `D = 4` and `L_{≤4} ≤ 8` is missing from the census.

**(e) The `L` values, checked by read-once structure.** Here "read-once depth" means the depth of the read-once tree after the best re-association.
- **L = 7 lines:** all 45 are read-once with read-once depth exactly 4.
- **L = 8 lines:** 391 are not read-once, 14 have read-once depth 5 and 2 have read-once depth 6. None has read-once depth ≤ 4, so no 7-leaf depth-4 formula exists for any of them, and `L = 8` is exact.
- **Consistency with an independent count.** I counted read-once NPN classes combinatorially (`ro_trees.py`: unlabeled series-reduced trees, A000669; 90 classes for n = 7). By read-once depth they split as 3:22, 4:48, 5:18, 6:2. The checker's classes split as follows:

| Read-once depth | Combinatorial count | Census (452) | Excluded (64) | Census + excluded |
|---|---|---|---|---|
| 3 | 22 | 0 | 22 | 22 |
| 4 | 48 | 45 | 3 | 48 |
| 5 | 18 | 14 | 4 | 18 |
| 6 | 2 | 2 | 0 | 2 |

  Every row matches exactly. The same tree count reproduces the repository's "133 of 261 eight-leaf trees have read-once depth 4".
- **Sanity anchor for the excluded classes.** An excluded read-once class with read-once depth 5 really has `D = 3`. `ro5_d3.py` exhibits `x0∧x1∧(x2∨(x3∧(x4∨x5∨x6)))`, which equals the 8-leaf depth-3 formula `((x0∧x1)∧(x2∨x3)) ∧ ((x2∨x4)∨(x5∨x6))` (checked by evaluation).

**(f) Random unnormalised formulas.** I drew 20000 random depth-≤4 formulas with 7 or 8 leaves:
- **How they were drawn.** Shapes come from random feasible splits. The literals are fully random, with all polarities free and no first-occurrence normalisation. Half the samples use a random surjection onto the 7 variables, half use random variables.
- **What came out.** 7549 samples had full support, giving 7428 distinct functions.
- **How they were checked.** I canonicalised each one by my own orbit minimum.
  - 3827 were in the census, each with census `L` ≤ the sample's leaf count.
  - 3601 were not in the census, and every one of them has a depth-3 formula by the `A op B` test.
  - **Violations: 0.** (A smaller first run, 3000 draws with seed 1, also gave 0 violations.)

**(g) Fault injection: the checker has teeth.** I made a copy of the census with three changes: line 100 removed, the `L` of line 5 changed from 8 to 7, and the orbit of line 7 doubled. My checker reported all three:
- the removed class: `MISSING CLASS (no depth-3 member, not in census): …3f5555ffff minL 8`;
- the wrong `L`: `minL 8 vs census 7` and `WITNESS FAILED`;
- the wrong orbit: `orbit 107520 vs census 215040`.

**What I did not check.**
- I did not count all full-support `D = 4`, `L_{≤4} ≤ 8` functions directly; that set has about 1.4·10⁸ elements. The orbit-size total is checked per class by stabilisers instead.
- My enumeration uses the same normalisation idea as the tool (first-occurrence order and positive first occurrences). That step is verified by the argument in §1 and empirically by (f), not by a second, differently normalised exhaustive run.

## 4. `h1_census.py`: coverage of each class and the `ℓ` passed to Lemma S

**Both forms cover the whole class.** Let `h(x) = g(π(x) ⊕ n) ⊕ o`.
- If `o = 0`: `h ∧ h' = (g ∧ g') ∘ (T × T')`, where the same input NP transform is applied to the copy. This preserves depth.
- If `o = 1`: `h ∧ h' = ¬(g ∨ g') ∘ (T × T')`, and `D(¬F) = D(F)`. Similarly `h ∨ h'` corresponds to `g ∧ g'`.
- Also `D(h) = D(g)`.

So running H1 for one representative in **both** forms (`for form in ("AND", "OR")`) covers every member of the class in both forms.

**The `ℓ` passed to Lemma S is the census value.** `HS.CASES[name] = (g, m, 4, L, form)` passes the census `L` as `ell`, with `d = 4`. In `do_case`, whatever the certification flags, the solver checks two things:
- `depth_at_most(g, m, 3)` is False and `depth_at_most(g, m, 4)` is True, so `D(g) = 4`;
- `sd_exists(g, m, 4, ell−1)` is False, so `L_{≤4}(g) ≥ ell`.

So a census `L` that was too large would raise an assertion error rather than give an unsound Lemma S instance. A value that was too small would only weaken the constraints.

**The shard records agree with the census.** For all 299 records present during the review:
- `g_tt` equals the key, and the class is in its shard (`index % 3`);
- `ell` equals the census `L`, `orbit` equals the census orbit, `D = 4` and `m = 7`;
- the survival result is UNSAT with `all_certificates_verified: true`; see m1 for what that flag covers.

**One caveat: completeness is not checked downstream.** The census's completeness is not checked by anything in the H1 pipeline; a missing class would simply never be run. That is why the census matters, and §3(d) is the check of it.

## Appendix A: `indep7.c` (reviewer's independent checker)

Build and run: `gcc -O2 -o indep7 indep7.c && ./indep7 experiments/krw_composition/results/slack7_census.txt 20000 2`.

<details><summary>source (365 lines)</summary>

```c
// indep7.c -- reviewer's independent re-derivation of the K = 7 slack census.
// Shares no code with tools/slack_census_patterns.cpp.  Different algorithms:
//  * formulas enumerated by an interval DP over a normalised leaf-literal
//    sequence (F[i][j][d] = functions of depth-<=d formulas whose leaves, left
//    to right, are exactly lits[i..j-1]); no explicit shape/gate lists;
//  * native unsigned __int128 truth tables (no special word-swap case);
//  * permutations by lexicographic next_permutation, orbit size by stabiliser
//    counting (|G| / |Stab|), not by a hash set of orbit members;
//  * D <= 3 decided exhaustively by "h = A op B with A, B depth <= 2";
//  * read-once recognition (finest AND/OR decomposition + Kraft depth);
//  * explicit witness formula for every census line, evaluated and checked;
//  * random unnormalised formulas (any shape/literals/polarities).
// Usage: indep7 CENSUS_FILE NSAMPLES SEED
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned __int128 u128;
#define N 7
#define GROUP (5040L * 128L * 2L)

static u128 VAR[N], NEGM[N];
static inline u128 flipv(u128 w, int i) { int s = 1 << i; return ((w & NEGM[i]) << s) | ((w >> s) & NEGM[i]); }
static int essential(u128 f, int i) { return flipv(f, i) != f; }
static int support(u128 f) { int m = 0; for (int i = 0; i < N; i++) if (essential(f, i)) m |= 1 << i; return m; }
static u128 lit(int v, int pol) { return pol ? ~VAR[v] : VAR[v]; }
static void hex128(u128 f, char* s) { sprintf(s, "%016llx%016llx", (unsigned long long)(f >> 64), (unsigned long long)f); }
static u128 parsehex(const char* s) { u128 r = 0; for (; *s; s++) { int c = *s; int d = c <= '9' ? c - '0' : (c | 32) - 'a' + 10; r = (r << 4) | (u128)d; } return r; }

// ---------------- hash table u128 -> (int val, int aux, int mark) ----------------
typedef struct { u128* k; int* v; int* aux; unsigned char* used; unsigned char* mark; size_t cap; size_t n; } HT;
static void ht_init(HT* h, size_t cap) { h->cap = cap; h->n = 0; h->k = calloc(cap, sizeof(u128)); h->v = calloc(cap, sizeof(int)); h->aux = calloc(cap, sizeof(int)); h->used = calloc(cap, 1); h->mark = calloc(cap, 1); }
static inline size_t hh(u128 x, size_t cap) { uint64_t a = (uint64_t)x, b = (uint64_t)(x >> 64); uint64_t z = a * 0xff51afd7ed558ccdULL ^ (b + 0x9e3779b97f4a7c15ULL) * 0xc4ceb9fe1a85ec53ULL; z ^= z >> 31; return (size_t)z & (cap - 1); }
static long ht_find(HT* h, u128 x) { size_t i = hh(x, h->cap); while (h->used[i]) { if (h->k[i] == x) return (long)i; i = (i + 1) & (h->cap - 1); } return -1; }
static long ht_insert(HT* h, u128 x, int v, int aux, int* isnew) {
    size_t i = hh(x, h->cap);
    while (h->used[i]) { if (h->k[i] == x) { *isnew = 0; return (long)i; } i = (i + 1) & (h->cap - 1); }
    h->used[i] = 1; h->k[i] = x; h->v[i] = v; h->aux[i] = aux; h->n++; *isnew = 1;
    if (h->n * 2 > h->cap) { fprintf(stderr, "hash table full\n"); exit(3); }
    return (long)i;
}

// ---------------- interval DP ----------------
typedef struct { u128* a; int n; } Set;
static Set F[9][9][5];
static int cmp128(const void* x, const void* y) { u128 a = *(const u128*)x, b = *(const u128*)y; return a < b ? -1 : a > b; }
static void set_dedupe(Set* s) {
    if (s->n <= 1) return;
    qsort(s->a, s->n, sizeof(u128), cmp128);
    int m = 1; for (int i = 1; i < s->n; i++) if (s->a[i] != s->a[m - 1]) s->a[m++] = s->a[i];
    s->n = m;
}
static int L_cur;
static void dp(int L, const u128* lits, int dmax) {
    for (int i = 0; i <= 8; i++) for (int j = 0; j <= 8; j++) for (int d = 0; d < 5; d++) { free(F[i][j][d].a); F[i][j][d].a = NULL; F[i][j][d].n = 0; }
    L_cur = L;
    for (int len = 1; len <= L; len++)
        for (int i = 0; i + len <= L; i++) {
            int j = i + len;
            for (int d = 0; d <= dmax; d++) {
                Set* s = &F[i][j][d];
                if (len == 1) { s->a = malloc(sizeof(u128)); s->a[0] = lits[i]; s->n = 1; continue; }
                if (d == 0) continue;
                long cap = 0;
                for (int k = i + 1; k < j; k++) cap += 2L * F[i][k][d - 1].n * F[k][j][d - 1].n;
                s->a = malloc(sizeof(u128) * (cap ? cap : 1)); s->n = 0;
                for (int k = i + 1; k < j; k++) {
                    Set *A = &F[i][k][d - 1], *B = &F[k][j][d - 1];
                    for (int x = 0; x < A->n; x++) for (int y = 0; y < B->n; y++) { s->a[s->n++] = A->a[x] & B->a[y]; s->a[s->n++] = A->a[x] | B->a[y]; }
                }
                set_dedupe(s);
            }
        }
}
// tree nodes for witnesses
typedef struct { int type, var, pol, l, r; } Nd;   // type 0 leaf, 1 AND, 2 OR
static Nd T[64]; static int nT;
static int seq_var[9], seq_pol[9];
static int rebuild(int i, int j, int d, u128 target) {
    if (j - i == 1) { int u = nT++; T[u] = (Nd){0, seq_var[i], seq_pol[i], -1, -1}; return u; }
    for (int k = i + 1; k < j; k++) {
        Set *A = &F[i][k][d - 1], *B = &F[k][j][d - 1];
        for (int x = 0; x < A->n; x++) for (int y = 0; y < B->n; y++)
            for (int op = 1; op <= 2; op++) {
                u128 v = op == 1 ? (A->a[x] & B->a[y]) : (A->a[x] | B->a[y]);
                if (v != target) continue;
                int u = nT++;
                int l = rebuild(i, k, d - 1, A->a[x]);
                int r = rebuild(k, j, d - 1, B->a[y]);
                T[u] = (Nd){op, 0, 0, l, r};
                return u;
            }
    }
    fprintf(stderr, "rebuild failed\n"); exit(4);
}
static u128 tev(int u) { if (T[u].type == 0) return lit(T[u].var, T[u].pol); u128 a = tev(T[u].l), b = tev(T[u].r); return T[u].type == 1 ? (a & b) : (a | b); }
static int tdepth(int u) { if (T[u].type == 0) return 0; int a = tdepth(T[u].l), b = tdepth(T[u].r); return 1 + (a > b ? a : b); }
static int tleaves(int u) { if (T[u].type == 0) return 1; return tleaves(T[u].l) + tleaves(T[u].r); }
static void tprint(int u, char* buf) {
    char tmp[16];
    if (T[u].type == 0) { sprintf(tmp, "%sx%d", T[u].pol ? "~" : "", T[u].var); strcat(buf, tmp); return; }
    strcat(buf, "("); tprint(T[u].l, buf); strcat(buf, T[u].type == 1 ? "&" : "|"); tprint(T[u].r, buf); strcat(buf, ")");
}

// ---------------- normalised sequences ----------------
// L = 7: x0..x6 positive.  L = 8: repeat at position q in 1..7 of variable v < q
// (positions other than q carry x0..x6 in order, positive), polarity pr.
static int NSEQ;
static int SQ_L[64], SQ_var[64][9], SQ_pol[64][9];
static void make_seqs(void) {
    NSEQ = 0;
    SQ_L[0] = 7; for (int p = 0; p < 7; p++) { SQ_var[0][p] = p; SQ_pol[0][p] = 0; } NSEQ = 1;
    for (int q = 1; q <= 7; q++) for (int v = 0; v < q; v++) for (int pr = 0; pr < 2; pr++) {
        int s = NSEQ++; SQ_L[s] = 8; int nx = 0;
        for (int p = 0; p < 8; p++) { if (p == q) { SQ_var[s][p] = v; SQ_pol[s][p] = pr; } else { SQ_var[s][p] = nx++; SQ_pol[s][p] = 0; } }
    }
}
static void load_seq(int s) { for (int p = 0; p < SQ_L[s]; p++) { seq_var[p] = SQ_var[s][p]; seq_pol[p] = SQ_pol[s][p]; } }

// ---------------- orbit enumeration ----------------
static int PERMS[5040][N];
static void make_perms(void) {
    int p[N]; for (int i = 0; i < N; i++) p[i] = i;
    int c = 0;
    while (1) {
        memcpy(PERMS[c++], p, sizeof p);
        int i = N - 2; while (i >= 0 && p[i] > p[i + 1]) i--;
        if (i < 0) break;
        int j = N - 1; while (p[j] < p[i]) j--;
        int t = p[i]; p[i] = p[j]; p[j] = t;
        for (int a = i + 1, b = N - 1; a < b; a++, b--) { t = p[a]; p[a] = p[b]; p[b] = t; }
    }
    if (c != 5040) { fprintf(stderr, "perm count %d\n", c); exit(5); }
}
// g(x) = f(y) with y_{p[i]} = x_i
static u128 permute(u128 f, const int* p) {
    u128 g = 0;
    for (int t = 0; t < 128; t++) {
        int y = 0; for (int i = 0; i < N; i++) if ((t >> i) & 1) y |= 1 << p[i];
        if ((f >> y) & 1) g |= (u128)1 << t;
    }
    return g;
}
typedef struct { u128 canon; long stab; int minL, best_seq, best_perm, best_neg, best_o; int has_d3; long e4hits; } OrbitInfo;
static HT E4, E3;
// members h(x) = f(P(x ^ n)) ^ o ; mark E4 members
static OrbitInfo orbit(u128 f, int use_tables) {
    OrbitInfo R; R.canon = f; R.stab = 0; R.minL = 99; R.best_seq = -1; R.best_perm = R.best_neg = R.best_o = -1; R.has_d3 = 0; R.e4hits = 0;
    for (int pi = 0; pi < 5040; pi++) {
        u128 g = permute(f, PERMS[pi]);
        int n = 0;
        for (int k = 0; k < 128; k++) {
            if (k) { int i = __builtin_ctz(k); g = flipv(g, i); n ^= 1 << i; }
            for (int o = 0; o < 2; o++) {
                u128 h = o ? ~g : g;
                if (h == f) R.stab++;
                if (h < R.canon) R.canon = h;
                if (!use_tables) continue;
                long e = ht_find(&E4, h);
                if (e >= 0) {
                    R.e4hits++; E4.mark[e] = 1;
                    if (E4.v[e] < R.minL) { R.minL = E4.v[e]; R.best_seq = E4.aux[e]; R.best_perm = pi; R.best_neg = n; R.best_o = o; }
                }
                if (ht_find(&E3, h) >= 0) R.has_d3 = 1;
            }
        }
    }
    return R;
}

// ---------------- depth <= 3 test: h = A op B, A, B depth <= 2 ----------------
static u128* D2; static long nD2;
static void make_D2(void) {
    u128 d1[14 * 14 * 2 + 14]; int n1 = 0;
    HT t1; ht_init(&t1, 1 << 12); int isn;
    for (int a = 0; a < 14; a++) for (int b = 0; b < 14; b++) for (int op = 0; op < 2; op++) {
        u128 x = lit(a >> 1, a & 1), y = lit(b >> 1, b & 1), v = op ? (x | y) : (x & y);
        ht_insert(&t1, v, 0, 0, &isn); if (isn) d1[n1++] = v;
    }
    HT t2; ht_init(&t2, 1 << 21);
    D2 = malloc(sizeof(u128) * 2L * n1 * n1); nD2 = 0;
    for (int a = 0; a < n1; a++) for (int b = 0; b < n1; b++) for (int op = 0; op < 2; op++) {
        u128 v = op ? (d1[a] | d1[b]) : (d1[a] & d1[b]);
        ht_insert(&t2, v, 0, 0, &isn); if (isn) D2[nD2++] = v;
    }
    fprintf(stderr, "depth<=1 functions (7 vars): %d, depth<=2 functions: %ld\n", n1, nD2);
}
static u128* Cbuf;
// returns 1 if h has a depth-<=3 formula; *csz gets max candidate list size
static int depth3(u128 h, long* csz) {
    *csz = 0;
    for (int form = 0; form < 2; form++) {
        u128 t = form ? ~h : h;     // AND case on t: t = A & B, A, B in D2 (D2 closed under complement)
        long nc = 0;
        for (long i = 0; i < nD2; i++) if ((D2[i] & t) == t) Cbuf[nc++] = D2[i];
        if (nc > *csz) *csz = nc;
        for (long i = 0; i < nc; i++) for (long j = i; j < nc; j++) if ((Cbuf[i] & Cbuf[j]) == t) return 1;
    }
    return 0;
}

// ---------------- read-once recognition: min read-once depth (99 if not read-once) ----------------
static u128 exq(u128 f, int set) { for (int i = 0; i < N; i++) if ((set >> i) & 1) f |= flipv(f, i); return f; }
static int ro_depth(u128 f, int vars) {
    if (__builtin_popcount(vars) == 1) { int v = __builtin_ctz(vars); return (f == VAR[v] || f == ~VAR[v]) ? 0 : 99; }
    int best = 99;
    for (int op = 0; op < 2; op++) {
        u128 g = op ? ~f : f;    // AND-decompose g
        int rem = vars, nb = 0, blocks[N];
        while (rem) {
            int v = __builtin_ctz(rem), found = 0;
            for (int sz = 1; sz <= __builtin_popcount(rem) && !found; sz++)
                for (int S = rem; S; S = (S - 1) & rem) {
                    if (!((S >> v) & 1) || __builtin_popcount(S) != sz) continue;
                    int R = vars & ~S;
                    if (R == 0 ? 1 : ((exq(g, R) & exq(g, S)) == g)) { blocks[nb++] = S; rem &= ~S; found = 1; break; }
                }
        }
        if (nb < 2) continue;
        int ok = 1;
        int ds[N];
        for (int b = 0; b < nb; b++) {
            u128 child = exq(g, vars & ~blocks[b]);
            if (op) child = ~child;
            ds[b] = ro_depth(child, blocks[b]);
            if (ds[b] >= 99) { ok = 0; break; }
        }
        if (!ok) continue;
        // smallest t with sum 2^{ds[b]} <= 2^t  (Kraft: binary op-tree over the children)
        long sum = 0; for (int b = 0; b < nb; b++) sum += 1L << ds[b];
        int t = 0; while ((1L << t) < sum) t++;
        // sanity: also verify g equals AND of the block projections
        u128 prod = ~(u128)0; for (int b = 0; b < nb; b++) prod &= exq(g, vars & ~blocks[b]);
        if (prod != g) { fprintf(stderr, "decomposition inconsistency\n"); exit(6); }
        if (t < best) best = t;
    }
    return best;
}

// ---------------- random unnormalised formulas ----------------
static uint64_t rs;
static uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static int rleaf_var[16], rleaf_pol[16], rleaf_cnt;
static u128 rform(int L, int d, int* depth) {
    if (L == 1) { int p = rleaf_cnt++; *depth = 0; return lit(rleaf_var[p], rleaf_pol[p]); }
    int half = 1 << (d - 1);
    int lo = L - half > 1 ? L - half : 1, hi = L - 1 < half ? L - 1 : half;
    int L1 = lo + (int)(rnd() % (uint64_t)(hi - lo + 1));
    int da, db;
    u128 a = rform(L1, d - 1, &da), b = rform(L - L1, d - 1, &db);
    *depth = 1 + (da > db ? da : db);
    return (rnd() & 1) ? (a & b) : (a | b);
}

int main(int argc, char** argv) {
    if (argc < 4) { fprintf(stderr, "usage: indep7 CENSUS NSAMPLES SEED\n"); return 2; }
    for (int i = 0; i < N; i++) { VAR[i] = 0; for (int t = 0; t < 128; t++) if ((t >> i) & 1) VAR[i] |= (u128)1 << t; NEGM[i] = ~VAR[i]; }
    make_perms(); make_seqs();
    // --- E4 (depth <= 4, full support, min L) and E3 (depth <= 3, any support)
    ht_init(&E4, 1 << 17); ht_init(&E3, 1 << 13);
    long e4raw = 0;
    for (int s = 0; s < NSEQ; s++) {
        u128 lits[9]; for (int p = 0; p < SQ_L[s]; p++) lits[p] = lit(SQ_var[s][p], SQ_pol[s][p]);
        dp(SQ_L[s], lits, 4);
        Set* top = &F[0][SQ_L[s]][4]; e4raw += top->n;
        for (int x = 0; x < top->n; x++) {
            if (support(top->a[x]) != 127) continue;
            int isn; long e = ht_insert(&E4, top->a[x], SQ_L[s], s, &isn);
            if (!isn && E4.v[e] > SQ_L[s]) { E4.v[e] = SQ_L[s]; E4.aux[e] = s; }
        }
        Set* t3 = &F[0][SQ_L[s]][3];
        for (int x = 0; x < t3->n; x++) { int isn; ht_insert(&E3, t3->a[x], 0, 0, &isn); }
    }
    printf("E4: %zu distinct full-support depth<=4 normalised-pattern functions (DP outputs %ld); E3: %zu depth<=3 pattern functions\n", E4.n, e4raw, E3.n);
    make_D2(); Cbuf = malloc(sizeof(u128) * nD2);
    // --- census
    FILE* fp = fopen(argv[1], "r"); if (!fp) { perror("census"); return 2; }
    char hs[64]; int cl; long co; int nc = 0; long sumorb = 0;
    static u128 cens[1000]; static int censL[1000]; static long censO[1000];
    while (fscanf(fp, "%63s %d %ld", hs, &cl, &co) == 3) { if (strlen(hs) != 32) { printf("BAD hex width %s\n", hs); } cens[nc] = parsehex(hs); censL[nc] = cl; censO[nc] = co; nc++; }
    fclose(fp);
    printf("census lines: %d\n", nc);
    int bad = 0, nL7 = 0; long maxc = 0; int rohist[2][100]; memset(rohist, 0, sizeof rohist);
    for (int c = 0; c < nc; c++) {
        u128 f = cens[c]; char b1[40], b2[40];
        if (c > 0 && !(cens[c - 1] < f)) { printf("NOT strictly sorted at %d\n", c); bad++; }
        if (support(f) != 127) { printf("line %d: support %x != 7f\n", c, support(f)); bad++; }
        OrbitInfo R = orbit(f, 1);
        long osz = GROUP / R.stab; sumorb += osz;
        if (GROUP % R.stab) { printf("line %d: stab does not divide\n", c); bad++; }
        if (R.canon != f) { hex128(R.canon, b1); hex128(f, b2); printf("line %d: not canonical (%s vs %s)\n", c, b2, b1); bad++; }
        if (osz != censO[c]) { printf("line %d: orbit %ld vs census %ld\n", c, osz, censO[c]); bad++; }
        if (R.minL != censL[c]) { printf("line %d: minL %d vs census %d\n", c, R.minL, censL[c]); bad++; }
        if (R.has_d3) { printf("line %d: orbit meets depth-3 pattern set\n", c); bad++; }
        if (R.minL == 7) nL7++;
        // witness formula for f from best member h = f(P(x^n))^o  =>  f(y) = h(P^{-1} y ^ n) ^ o
        load_seq(R.best_seq);
        u128 lits[9]; for (int p = 0; p < SQ_L[R.best_seq]; p++) lits[p] = lit(SQ_var[R.best_seq][p], SQ_pol[R.best_seq][p]);
        dp(SQ_L[R.best_seq], lits, 4);
        // the member h itself:
        u128 h = permute(f, PERMS[R.best_perm]); for (int i = 0; i < N; i++) if ((R.best_neg >> i) & 1) h = flipv(h, i); if (R.best_o) h = ~h;
        nT = 0; int root = rebuild(0, SQ_L[R.best_seq], 4, h);
        if (tev(root) != h) { printf("line %d: rebuilt member formula wrong\n", c); bad++; }
        for (int u = 0; u < nT; u++) {
            if (T[u].type == 0) { int xi = T[u].var; T[u].var = PERMS[R.best_perm][xi]; T[u].pol ^= (R.best_neg >> xi) & 1; }
        }
        if (R.best_o) for (int u = 0; u < nT; u++) { if (T[u].type == 0) T[u].pol ^= 1; else T[u].type = 3 - T[u].type; }
        int ok = tev(root) == f && tdepth(root) <= 4 && tleaves(root) == censL[c];
        if (!ok) { printf("line %d: WITNESS FAILED\n", c); bad++; }
        long csz; int d3 = depth3(f, &csz); if (csz > maxc) maxc = csz;
        if (d3) { printf("line %d: depth-3 formula exists (D <= 3)!\n", c); bad++; }
        int rd = ro_depth(f, 127); rohist[censL[c] - 7][rd]++;
        if (censL[c] == 7 && rd != 4) { printf("line %d: L=7 but read-once depth %d\n", c, rd); bad++; }
        if (censL[c] == 8 && rd <= 4) { printf("line %d: L=8 but read-once depth %d\n", c, rd); bad++; }
        if (c < 3 || c == nc - 1) { char buf[512] = ""; tprint(root, buf); hex128(f, b1); printf("  witness %s L=%d: %s  (ro-depth %d, max depth-3 candidate list %ld)\n", b1, censL[c], buf, rd, csz); }
    }
    printf("census checks: %d problems; L=7 classes %d; sum of orbit sizes %ld; max D2 candidate list %ld\n", bad, nL7, sumorb, maxc);
    for (int l = 0; l < 2; l++) { printf("census L=%d read-once depth histogram:", 7 + l); for (int d = 0; d < 100; d++) if (rohist[l][d]) printf(" %d:%d", d, rohist[l][d]); printf("\n"); }
    { long mk = 0; for (size_t i = 0; i < E4.cap; i++) if (E4.used[i] && E4.mark[i]) mk++; printf("distinct E4 functions in census orbits: %ld of %zu\n", mk, E4.n); }
    // --- uncovered E4 functions: their classes must all have D <= 3
    long uncovered_classes = 0, unc_no_d3 = 0, unc_d2fail = 0, unc_funcs = 0; int exL[100] = {0}, exro[100] = {0};
    for (size_t i = 0; i < E4.cap; i++) {
        if (!E4.used[i] || E4.mark[i]) continue;
        u128 f = E4.k[i];
        OrbitInfo R = orbit(f, 1);   // marks the class
        uncovered_classes++; unc_funcs += R.e4hits;
        long csz; int d3 = depth3(f, &csz); exL[R.minL]++; exro[ro_depth(f, 127)]++;
        if (!R.has_d3) { char b[40]; hex128(R.canon, b); printf("MISSING CLASS (no depth-3 member, not in census): %s minL %d\n", b, R.minL); unc_no_d3++; }
        if (!d3) { char b[40]; hex128(R.canon, b); printf("uncovered class %s: depth-3 pattern member=%d but D2 test found no depth-3 formula\n", b, R.has_d3); unc_d2fail++; }
    }
    printf("E4 hits (with multiplicity |Stab|) outside census orbits: %ld in %ld classes; classes without depth-3 member: %ld; D2-test disagreements: %ld\n",
           unc_funcs, uncovered_classes, unc_no_d3, unc_d2fail);
    printf("excluded classes by minL:"); for (int d = 0; d < 100; d++) if (exL[d]) printf(" L%d:%d", d, exL[d]); printf("; by read-once depth:"); for (int d = 0; d < 100; d++) if (exro[d]) printf(" %d:%d", d, exro[d]); printf("\n");
    // --- random unnormalised formulas
    long ns = atol(argv[2]); rs = 0x9E3779B97F4A7C15ULL ^ (uint64_t)atol(argv[3]) * 0x2545F4914F6CDD1DULL; if (!rs) rs = 1;
    HT seen; ht_init(&seen, 1 << 20);
    long full = 0, distinct = 0, in_c = 0, in_c_ok = 0, d3c = 0, viol = 0;
    for (long it = 0; it < ns; it++) {
        int L = (rnd() % 4 == 0) ? 7 : 8;
        // random literals: half the time a random surjection onto the 7 vars, otherwise fully random variables
        int mode = rnd() & 1;
        if (mode) {
            int perm[N]; for (int i = 0; i < N; i++) perm[i] = i;
            for (int i = N - 1; i > 0; i--) { int j = rnd() % (i + 1); int t = perm[i]; perm[i] = perm[j]; perm[j] = t; }
            int q = L == 8 ? (int)(rnd() % 8) : -1, nx = 0;
            for (int p = 0; p < L; p++) rleaf_var[p] = (p == q) ? (int)(rnd() % N) : perm[nx++];
        } else for (int p = 0; p < L; p++) rleaf_var[p] = rnd() % N;
        for (int p = 0; p < L; p++) rleaf_pol[p] = rnd() & 1;
        rleaf_cnt = 0; int dep; u128 f = rform(L, 4, &dep);
        if (dep > 4 || rleaf_cnt != L) { printf("sampler bug\n"); return 7; }
        if (support(f) != 127) continue;
        full++;
        int isn; ht_insert(&seen, f, L, 0, &isn);
        if (!isn) continue;
        distinct++;
        OrbitInfo R = orbit(f, 0);
        int lo = 0, hi = nc - 1, found = -1;
        while (lo <= hi) { int m = (lo + hi) / 2; if (cens[m] == R.canon) { found = m; break; } if (cens[m] < R.canon) lo = m + 1; else hi = m - 1; }
        if (found >= 0) { in_c++; if (censL[found] <= L) in_c_ok++; else { printf("sample with L=%d but census L=%d\n", L, censL[found]); viol++; } }
        else { long csz; if (depth3(f, &csz)) d3c++; else { char b[40]; hex128(R.canon, b); printf("SAMPLE NOT COVERED: class %s (L=%d), no depth-3 formula\n", b, L); viol++; } }
    }
    printf("samples: %ld drawn, %ld full support, %ld distinct functions; in census %ld (L ok %ld); not in census but D<=3 %ld; violations %ld\n",
           ns, full, distinct, in_c, in_c_ok, d3c, viol);
    return 0;
}
```

</details>

## Appendix B: `ro_trees.py` (read-once class count by read-once depth)

<details><summary>source</summary>

```python
# Count unlabeled series-reduced rooted trees (= read-once NPN classes, alternating
# AND/OR labels, root label fixed modulo output negation) with n leaves, by
# minimal binary depth (Kraft: depth(node) = ceil(log2(sum 2^depth(child)))).
from functools import lru_cache
from collections import Counter
import math

@lru_cache(None)
def trees(n):
    """all trees with n leaves as canonical nested sorted tuples; leaf = ()"""
    if n == 1:
        return [()]
    out = set()
    # multisets of >= 2 subtrees with leaf counts summing to n
    def parts(rem, maxn, cur):
        if rem == 0:
            if len(cur) >= 2:
                yield list(cur)
            return
        for k in range(min(rem, maxn), 0, -1):
            cur.append(k)
            yield from parts(rem - k, k, cur)
            cur.pop()
    for p in parts(n, n - 1, []):
        # choose subtrees for each part (multiset)
        def pick(i, acc):
            if i == len(p):
                out.add(tuple(sorted(acc)))
                return
            for t in trees(p[i]):
                pick(i + 1, acc + [t])
        pick(0, [])
    return sorted(out)

def depth(t):
    if t == ():
        return 0
    s = sum(2 ** depth(c) for c in t)
    return math.ceil(math.log2(s))

for n in range(1, 9):
    ts = trees(n)
    print(n, len(ts), sorted(Counter(depth(t) for t in ts).items()))
```

Output: `7 90 [(3, 22), (4, 48), (5, 18), (6, 2)]` and `8 261 [(3, 20), (4, 133), (5, 84), (6, 22), (7, 2)]`.

</details>
