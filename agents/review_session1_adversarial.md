# Adversarial review — session 1 (independent agent)

Date: 2026-12-01. Scope: items 1–8 of the review brief. I rebuilt each critical
argument myself and tested hypotheses with throwaway programs (kept in
`/tmp/claude-0/review/`, not part of the repo). I modified no existing file and
used at most one core.

## Summary ranking

| # | Severity | Item | One-line finding |
|---|---|---|---|
| S1 | **Serious (methodological)** | circuit_sat / certification claims | The "exactly s gates, no dead gates" CNF is **not monotone in s**. UNSAT at s does **not** imply C(f) > s (XOR₃ over B₂: SAT at s=2, UNSAT at s=3, SAT at s≥4). A single DRUP certificate at s = C−1 is therefore not a lower-bound certificate, contrary to `formal_verification/README.md:8,17`, `A1:60`, `README.md:19`. No reported number is wrong, because `min_circuit_size` scans upward. |
| S2 | **Serious (experimental design)** | H1 test (`and_of_copies.py`, `certify_lower_bounds.py h1`) | g ranges over NPN representatives, but `g ∧ g'` is **not** invariant under negating g's output: `¬g ∧ ¬g' = ¬(g ∨ g')`. Half of each class (the OR form) is never tested, so "H1 holds" cannot follow from the current runs. I tested the OR form on 7 of the 34 slack classes and all 7 hold. 27 are untested. |
| S3 | **Moderate (trusted base)** | drup_check parser | Prints **VERIFIED on satisfiable formulas** for valid or near-valid DIMACS: a SATLIB `%` end marker, a clause split across lines, or a non-numeric token. The pipeline never produces these inputs (`write_dimacs` writes one integer clause per line). The core propagation and RUP logic passed 5000 fuzz cases against a naive checker with 0 disagreements. |
| M1 | Minor (wrong count) | A2 / RESEARCH_STATE | It is "35 slack classes", but the true number is **34** (33 full-support 4-variable classes plus 1 three-variable class). "34 classes at n=4 (listed by and_of_copies.py)" should say 33. |
| M2 | Minor (wrong statement) | foundations.md / README | "`P ⊄ NC¹` is weaker than P ≠ NP" is false as an implication: neither is known to imply the other. "`NC¹ ⊆ L ⊆ P`" holds only for *uniform* NC¹, while the same line defines NC¹ non-uniformly. |
| M3 | Minor (overstatement) | README.md:18–19 | "each checked by at least two independent methods, and with machine-checkable UNSAT certificates for lower bounds" overstates the session-1 state (see below). |
| M4 | Minor (doubtful claim) | barriers.md:40–42 | "gate elimination for linear bounds [is] natural or naturalizable" is unsupported, and doubtful for the affine-disperser bounds. |
| M5 | Minor (convention) | circuit_sat.py:158–166 | `trivial_size` gives ¬x_i and the constants size 0. In the standard B₂ model they cost 1. This matches Knuth's convention, but the convention is not stated in A1. |
| M6–M12 | Minor | various | Proof-sketch gaps, doc inconsistencies, stale-binary caching, a missing regression test (details below). |

**What survived (checked, no issue found):** the circuit_sat CNF clauses and the
normal-gate / non-degenerate / no-dead-gate reduction for both bases; both
brute_circuits prunings; the formula_sat padding, symmetry breaking and CEGAR
soundness; the drup_check propagation core; both closure programs; Lemma 1 and
its corollary; the krw_small equivalence reductions and `compose`. The n=4 B₂
table matches Knuth's **full per-function** distribution
(10, 60, 456, 2474, 10624, 24184, 25008, 2720), not just the partial class
counts the repo cites. That is stronger evidence than the repo claims.

---

## S1 — Non-monotone circuit encoding: an UNSAT certificate at one s is not a lower bound

**Where.** `tools/circuit_sat.py:52–123` (`build_cnf`: exactly s gates, output =
last gate, every other gate has fan-out ≥ 1, gates normal and non-degenerate).
The claims that rely on monotonicity:
* `formal_verification/README.md:8`: "Lower bound (no circuit … of size … ≤ s): (a) UNSAT answer plus (b) a DRUP proof".
* `formal_verification/README.md:17`: "the CNF is satisfiable iff the object exists".
* `approaches/A1_exact_circuit_complexity.md:60`: "C(MAJ₃)=4 … SAT + DRUP certificate for the size-3 UNSAT instance | Verified".
* `README.md:19`: "machine-checkable UNSAT certificates for lower bounds".
* `tools/test_tools.py:72` certifies only s = 3 for MAJ₃.

**Counterexamples (run with `build_cnf` + CaDiCaL, `/tmp/claude-0/review/t_proof.py`).**
Satisfiability of the exactly-s CNF for s = 1..8:

| f | basis | s=1..8 | true C |
|---|---|---|---|
| XOR₂ (n=2) | B₂ | 1 0 1 1 1 1 1 1 | 1 |
| XOR₃ | B₂ | 0 1 0 1 1 1 1 1 | 2 |
| MAJ₃ | B₂ / U₂ | 0 0 0 1 1 1 1 1 | 4 |
| XOR₃ | U₂ | 0 0 0 0 0 1 1 1 | 6 |

XOR₂ by hand: with n = 2 and two gates, gate 1 must read gate 0 (no dead gates). It
then has the form op(x_i, gate0) with op a normal non-degenerate function. No
such op gives x₀⊕x₁ unless gate 0 is a projection, which is forbidden. So the
CNF is UNSAT at s=2 even though a 1-gate circuit exists.

**Consequences.**
1. The values currently reported are correct, because `min_circuit_size`
   (lines 182–199) scans s = 1, 2, … upward and stops at the first SAT. Every
   UNSAT below the reported size was really solved, but none of them is certified.
2. A certificate for "UNSAT at s = C−1" alone certifies nothing about sizes
   ≤ C−2. Example: an UNSAT certificate for XOR₃/B₂ at s=3 exists, yet C(XOR₃)=2.
3. A downward scan or bisection over `exists_circuit` (krw_small already scans
   depth downward, a natural pattern to copy) would return **wrong** sizes. For
   XOR₃/B₂ a downward scan from 4 stops at s=3 and reports C=4.

**Fix.** Do one of the following:
* Certify UNSAT for **every** s from the trivial lower bound up to C−1. This is cheap, since small s are easy.
* Add an "at most s" encoding and certify that instead. Options: let the output be any gate, and drop or relax the fan-out constraint, or allow a "pass-through" padding gate.
* Prove and document a padding lemma, which does not hold for this encoding.

In every case, state in `circuit_sat.py` and `formal_verification/README.md`
that the CNF encodes "exactly s gates with no dead gates" and that only an
upward scan is valid. Note the contrast with `formula_sat`: its complete-tree
encoding *is* monotone (padding by `l∧l`), so there one UNSAT certificate at d
does certify D > d.

---

## S2 — H1 is tested only on half of each NPN class

**Where.**
* `experiments/krw_composition/and_of_copies.py:1–15, 157–174`: only `compose(AND2, 2, g, m)` for NPN representatives g.
* `experiments/krw_composition/certify_lower_bounds.py:59–60` (h1 mode): AND only.
* `approaches/A2_krw_composition.md:59–61, 86–88`: "These are the only candidates for counterexamples to H1".
* `RESEARCH_STATE.md:52–54`.

**Argument.** H1 says D(g∧g') = D(g)+1 for *every* non-constant g. An NPN class
contains g∘σ and ¬(g∘σ). Input transforms σ applied to both copies preserve
depth. Output negation does not: ¬g ∧ ¬g' = ¬(g ∨ g'), so H1 for ¬g is
equivalent to D(g ∨ g') = D(g)+1, which is a different instance. The docstring
line 3 says "(By duality the same then holds for OR.)". That is circular: the
duality step needs H1 for ¬g, and ¬g is exactly the case the NPN reduction
removed. The slack-0 classes are fine for both forms, because Lemma 1 gives
L(g∨g') = 2L(g) as well. The 34 slack classes need both AND and OR instances
(fewer when ¬g is input-equivalent to g). The caterpillar mode of
`certify_lower_bounds.py` (line 70) already does both, which shows the author
knows the issue for caterpillars but not for the slack-class sweep.

**What I ran** (`/tmp/claude-0/review/h1_or.py`, CEGAR, one core). D(g∨g') ≤ D(g)
is UNSAT, so the OR form holds, for 7 of the 34 classes:

| g (truth table) | m | D(g) | L(g) | time |
|---|---|---|---|---|
| 00010110 | 3 | 4 | 8 | 6.5 s |
| 0000000000011111 | 4 | 3 | 4 | 0.1 s |
| 0000000001111111 | 4 | 3 | 4 | 0.3 s |
| 0000000101111111 | 4 | 4 | 7 | 36.9 s |
| 0000000110101110 | 4 | 4 | 7 | 55.2 s |
| 0000000111101011 | 4 | 4 | 7 | 41.8 s |
| 0000000100101101 | 4 | 4 | 8 | 54.2 s |

I found no counterexample, but 27 OR instances remain untested.

**Fix.** Run `compose(OR2, …)` (equivalently, test ¬g) for every slack class,
in both `and_of_copies.py` and `certify_lower_bounds.py h1`. Change the A2 and
RESEARCH_STATE wording to "34 classes × {AND, OR}".

---

## S3 — drup_check: the parser can produce VERIFIED on satisfiable formulas

**Where.** `tools/drup_check/drup_check.cpp:139–154` (`read_clause_line`) and
`:163–166` (CNF read loop). Each *line* is treated as one clause, and `atoi`
maps any non-numeric token to 0, which acts as a clause terminator.

**Reproduced** with the compiled checker and an empty or trivial proof:

| Input (formula is satisfiable) | Checker output |
|---|---|
| `p cnf 2 2 / 1 2 0 / -1 2 0 / % / 0` (SATLIB end marker) | `VERIFIED` (`%` becomes the empty clause) |
| `p cnf 3 3 / 1 2 / 3 0 / -1 0 / -2 0` (clause `1 2 3` split over two lines) | `VERIFIED` (reads `(1∨2)` and `(3)`) |
| `p cnf 2 1 / 1 x 2 0 / -1 0` | `VERIFIED` (reads `(1)`) |
| proof line `99999999999 0` | abort (`std::length_error`), exit 134. Not unsound, but a crash. |

Several clauses on one line silently drop the later ones. That is sound for
the CNF, because it weakens the formula, and sound for the proof, because those
lemmas are never added.

**Not exploitable in the current pipeline.** `certify.write_dimacs` writes one
clause per line with integer literals, and pysat proofs are one lemma per line.
But the header (lines 8–16) claims that VERIFIED implies UNSAT in general, and
this file is the trusted base named in `formal_verification/README.md`.

**Core logic: no issue found.** I wrote an independent naive RUP checker
(full-scan unit propagation, same semantics: deletions ignored, tautologies
dropped, duplicate literals merged). I compared verdicts on 5000 random
CNF+proof pairs: 2–10 variables, clauses of length 0–6, proofs biased toward
genuine RUP lemmas, random deletions and empty clauses. Results: **0
disagreements**, and **0 VERIFIED on a satisfiable formula** (brute-force
check) (`fuzz_drup.py`, `fuzz_drup2.py`). By reading the code I also checked:
* watch invariants after `add_clause` when nf=1, nf≥2, or all literals false (sets `top_conflict`);
* invariants after `backtrack`, since top-level assignments are never undone;
* lemma literals already true or false at top level;
* tautologies and duplicate literals;
* an empty lemma, and `d 0` / bare `d` lines;
* conflicts during CNF reading.

**Fix.** Parse both files as a token stream: clauses end at `0` regardless of
newlines. Reject any token that is not a full integer (`strtol` with an
end-pointer check, plus a range check against the header's variable count).
Treat `%` and other junk as a hard error, and fail closed on any parse error.
Also check the clause count against the header.

---

## Item-by-item verdicts

### 1. `tools/circuit_sat.py` — reduction sound; encoding non-monotone (S1); convention note (M5)

* **Normal-gate reduction (both bases): sound.** B₂ and U₂ (all functions
  except XOR/XNOR) are closed under negating either input and the output.
  Process gates in topological order: absorb the negations of already-flipped
  inputs into the gate, then flip the gate if g(0,0)=1. The graph is unchanged,
  and the circuit computes f ⊕ f(0).
* **Forbidding degenerate gates: sound.** After normalization a degenerate gate
  is 0, p or q. A projection is bypassed by redirecting its consumers (size −1).
  A constant-0 gate turns each consumer h(0,y) into 0 or y (h is normal), so
  the consumers can be bypassed recursively. The docstring's "they can be
  bypassed" glosses over this constant case, but it holds.
* **No dead gates except the last: sound.** In a minimum circuit every gate
  reaches the output, so the output is the unique sink and comes last in any
  topological order.
* **Forbidden patterns: correct.** The B₂ list `(0,0,0),(0,1,1),(1,0,1)` is
  const, p, q, with patterns `(f01,f10,f11)`. U₂ adds `(1,1,0)` (XOR). Since
  XNOR normalizes to XOR, XNOR is excluded too.
* **Gate semantics (lines 84–107): correct.** The "node ≠ p" literal has the
  right polarity, inputs at t are resolved by `(t>>node)&1`, the (0,0) case
  forces 0, and `F(i,p,q)` means p = value of node j, q = value of node k. This
  is consistent with `simulate` (`f[(0,1)]` ↔ `~a&b` with a = node j) and with
  `gates_str`.
* **t=0:** omitting it is correct, since every normal circuit outputs 0 at the
  all-zero input and g(0)=0 is asserted.
* **Dead-gate clause (113–122): correct.** It covers every pair (min, max)
  containing i at every later gate.
* **Empirical check, independent of the repo code**
  (`/tmp/claude-0/review/brute_var3.cpp`). I enumerated all circuits using
  **all** basis gate types (16 for B₂, 14 for U₂, including constants,
  projections and non-normal gates), with no pruning (n=3, ≤4 gates) or with
  duplicate-only pruning (U₂, n=3, ≤5 gates). For every non-trivial 3-input
  function, the unrestricted minimum equals the normalized minimum (0
  mismatches). The only differences are the 8 trivial functions.
* **M5, `trivial_size` (158–166).** Constants and ¬x_i get size 0. In the
  strict B₂ gate model, ¬x_i and the constants cost 1 (unrestricted enumeration:
  `0x33`, `0x55`, `0x0f`, `0xff` and `0x00` each cost 1). For U₂ "with free
  negations", 0 is natural. The choice matches Knuth (cost 0 = 10 functions for
  n=4, which includes the ¬x_i), and it only affects trivial functions. Fix:
  state the convention ("size up to output negation; literals and constants
  cost 0") in the A1 doc and the `npn_table` output.

### 2. `tools/brute_circuits.cpp` — no soundness issue; the proof sketch is slightly incomplete (M6)

**My rebuilt proof.** Take a minimum, normalized circuit for g. All node
functions in it are pairwise distinct, distinct from the inputs, and non-zero;
otherwise redirect, or bypass as in item 1, and get a smaller circuit. So
pruning (1) never removes it, under *any* topological order.

Now order its gates greedily: at each step place the available gate (all inputs
already placed) with the least label (j,k,op). Here j<k are the *current*
positions of its two inputs, and op is re-expressed for that input order
(`a&~b` ↔ `~a&b` may swap). A gate's label is fixed from the moment it becomes
available, because its inputs' positions never change afterwards. Two available
gates with equal labels would compute the same function, which is impossible,
so labels are distinct.

Suppose the gate at position m+1 does not read position m. Then it was already
available at step m with the same label, so label(m) < label(m+1). Hence the
greedy order passes pruning (2), and g is recorded at gate s.

The header's sketch (lines 13–16) omits two points: label strictness, which
relies on (1) or on the distinctness of functions, and the fact that labels
refer to positions in the reordered circuit. Fix: add two sentences.

**Hunting for a counterexample.** I wrote the same enumerator without pruning
(2), keeping duplicate pruning only. Outputs are **byte-identical** to
`brute_circuits` for:

| n | S | basis | functions |
|---|---|---|---|
| 3 | 4 | B₂ | 128 |
| 3 | 5 | U₂ | — |
| 3 | 6 | U₂ | — |
| 4 | 4 | B₂ | — |
| 4 | 4 | U₂ | — |
| 4 | 5 | B₂ | 18904 |
| 4 | 5 | U₂ | 5027 |

I also checked duplicate pruning against the fully unpruned, all-gate-type
enumerator (item 1). I could not construct a counterexample, and the proof
above says none exists.

### 3. `tools/formula_sat.py` — no issue found

* **Padding:** any De Morgan formula of depth ≤ d becomes a complete depth-d
  tree by repeatedly replacing a shallow leaf l with l∧l. The symmetry breaking
  allows equal siblings (it forbids only a > b), so the padded trees remain
  representable.
* **Constants** are never needed for non-constant f. Simplifying 0/1 leaves
  through AND/OR never increases depth.
* **Sibling-leaf ordering** is sound: each constraint touches only one pair of
  bottom siblings under a commutative gate, and the constraints are independent
  of each other.
* **Gate clauses (lines 73–74)** are the exact CNF of y = a ? (l∧r) : (l∨r).
  Leaf clauses are correct, including d=0.
* **CEGAR soundness:** any formula of depth ≤ d, padded and sibling-sorted,
  satisfies the CNF restricted to any point set P. So UNSAT on P implies
  D(f) > d, and by padding the same holds for all smaller d. SAT answers are
  re-evaluated on all 2ⁿ inputs (`eval_tree`), which does not share code with
  the encoding.
* **Reproduced:** `min_depth` equals `depth_closure` on **all 221**
  non-constant 4-input NPN classes (10.9 s, `/tmp/claude-0/review/fs4.py`).
  `test_tools.py` only checks n=3. **M10:** add the n=4 check to the test suite.

### 4. `tools/drup_check/drup_check.cpp` — core sound; parser unsound on non-pipeline inputs (S3)

See S3. A second, minor point (**M11**): `certify._checker`
(`tools/certify.py:18–24`) runs whatever file is at
`$TMPDIR/pvnp_drup_check`, provided its mtime is at least the source's mtime.
A stale or foreign binary there becomes the trusted checker. Likewise,
`and_of_copies.formula_size_small` (lines 218–220) compiles `size_closure` to
`/tmp` only if the file is missing, so it never rebuilds after a source change.
Fix: build into a repo-local `build/` directory and key the cache on a hash of
the source.

### 5. `depth_closure.cpp`, `size_closure.cpp` — no correctness issue

* **depth_closure:** at iteration d, `cur` is exactly F_{d−1}. Pairs with b ≥ a
  are enough because AND and OR are commutative. New functions go into a
  separate `add` vector, so there is no same-round contamination.
* **size_closure:** `lev[k]` is exactly the set of functions with L = k. If
  L(f) = k with f = A op B, then L(A) + L(B) = k exactly; a smaller sum would
  contradict minimality. So the split i = min(L(A), L(B)) ≤ k/2 finds f. The
  loop never iterates over `lev[k]` while pushing to it.
* **Constants:** pre-marking the constants as reached (`L[0]=L[M]=0`) is
  harmless, since constants never help build non-constant functions.
* **Outputs:** max L = 16 (XOR₄, matching Khrapchenko's 16) and max D = 5 for n=4.
* **M8 (doc):** `depth_closure`'s header says it outputs "every non-constant
  reachable function", but it also prints both constants with D = 1. This is
  harmless in the current uses, which skip constants.

### 6. Lemma 1 and corollary (`approaches/A2_krw_composition.md:43–61`) — correct

I re-derived the proof:
* Pick c with f(·,c) ∈ {z, ¬z} and b with h(b) = c.
* The restriction y = b makes φ compute g or ¬g. Constant simplification
  removes every Y-leaf, never adds leaves, and preserves the function.
  Non-constancy follows from g being non-constant.
* So #X-leaves ≥ min(L(g), L(¬g)) = L(g). L(¬g) = L(g) holds because De Morgan
  swaps AND/OR and negates leaves without changing the leaf count.
* The symmetric argument uses f(c',·) and a with g(a) = c'.
* Equality for AND/OR follows by substitution.

Corollary: D ≥ ⌈log₂ L⌉ gives D(g∧g') ≥ ⌈log₂ 2L(g)⌉ = 1 + ⌈log₂ L(g)⌉, and
"H1 for slack-0 g" follows. The argument covers OR equally, which matters for S2.

### 7. `krw_small.py` and `boolfn.compose` — reductions correct; docstring confusing (M9)

**Completeness argument.**
* Permuting or negating g's inputs, applied identically in every block, is a
  variable renaming of f∘g.
* f∘(¬g) = f'∘g with f'(y) = f(¬y) and D(f') = D(f). f ranges over *all*
  P/N_out classes, not over input-negation classes, so f' is covered.
* Permuting f's inputs permutes blocks, and output negation preserves D.
* Hence no (f, g) pair is lost.

**Checks.**
* Class counts: 4 classes for k=2, 34 for k=3, 2 for m=2, 10 for m=3. These
  agree with the logs.
* `compose` is correct (`test_conventions`, and by reading the code).
* For **all 100** full-support pairs (f, g) with k = m = 2, not just the 8
  representatives, the closure gives defect 0, and every value in
  `krw_k2_m2.json` matches the closure (`/tmp/claude-0/review/krw22.py`).

**M9.** Line 12 says "we do NOT use this last reduction", yet g *does* range
over NPN representatives, which is that reduction; f absorbs it. The code is
right and the sentence is misleading. Suggested rewording: "g's output negation
is absorbed by f, which is why f is not reduced modulo input negations."

### 8. Overall claims, foundations, barriers, citations

**M1 (count).** Running both closure programs over all n ≤ 4 NPN classes gives
slack 1 for 34 of the 221 non-constant 4-input classes. **One** of the 34 is
the 3-variable class 00010110, embedded as a 4-input function. So:
* 33 full-support 4-variable classes plus 1 three-variable class = **34**
  distinct slack classes;
* "35" (`A2:103`, `RESEARCH_STATE.md:53, 99`) double-counts;
* "34 classes at n = 4 (listed by and_of_copies.py)" (`A2:87`) should be 33,
  because `and_of_copies` lists full-support classes per m;
* `RESEARCH_STATE.md:70–73` ("exactly 34 among the 221") is correct.

The two depth-3 slack classes are 0000000000011111 and 0000000001111111
(L = 4). Both are caterpillars.

**M2 (wrong statements).**
* `README.md:21` and `foundations.md:95` say P ⊄ NC¹ is "a weaker separation
  than P ≠ NP". It is not known to be implied by P ≠ NP, nor to imply it; the
  two are incomparable as far as is known. What is true is that P ⊄ NC¹/poly
  is a statement about formula lower bounds, weaker than NP ⊄ P/poly in
  difficulty terms. Suggested wording: "a different separation, not known to
  follow from or to imply P ≠ NP".
* `foundations.md:37`: "NC¹ ⊆ L ⊆ P" is true for (log-space) *uniform* NC¹.
  The non-uniform NC¹ defined on the same line contains undecidable unary
  languages, so it is not in P.

**M3 (overstatement), `README.md:18–19`.**
* The KRW composition depths on 6–9 variables come from **one** method
  (CEGAR SAT). Only the tool is cross-validated, at n ≤ 4.
* The n=4 U₂ table was not yet cross-checked when written.
* The only certificates in the session-1 commit are the MAJ₃ s=3 test
  instance, which by S1 is not a lower-bound certificate, and
  `certify_lower_bounds.py`, which is untracked and in progress.
* Suggested wording: "tools cross-validated by independent methods on n ≤ 4;
  certificates being added".

**M4, `barriers.md:40–42`.** "Gate elimination for linear bounds" being
"natural or naturalizable" is not a claim I know Razborov–Rudich to make. The
3n and 3.1n bounds rest on properties (affine dispersers) that are not known to
be constructive. Either cite a source or remove gate elimination from the
list. Also, natural proofs as stated targets superpolynomial bounds.

**Other notes.**
* `barriers.md:66–68`: "P = NP via a polynomial-size LP for an NP-hard polytope
  claims are refuted unconditionally" is slightly broad. FMPTW refutes extended
  formulations of the TSP, cut and stable-set polytopes, which is the standard
  case. Suggest "for these polytopes".
* `caterpillar_h1.py:7` (untracked, in progress): "they have the largest
  depth/size slack among small functions" is unsupported. At n ≤ 4 the maximum
  slack is 1 and 34 classes reach it.
* **Citations checked, none found wrong:** KW 1990 (SIDMA 3(2)), KRW 1995
  (CC 5), EIRS 2001, GMWW STOC 2014 / SICOMP 2017, Håstad 1998 (SICOMP 27(1)),
  Tal FOCS 2014, Dinur–Meir CCC 2016, dRMNPR FOCS 2020, BGS 1975, RR 1997,
  AW 2009, CHOPRS ITCS 2020 / JACM 2022, FMPTW JACM 2015, Rothvoß JACM 2017,
  BIP JAMS 2019, Blum TCS 1984, FGHK FOCS 2016, Li–Yang STOC 2022,
  Schnorr 1974, Khrapchenko 1971, Cook–Reckhow 1979, Haken 1985,
  Williams (all three), Murray–Williams 2018.
* Not checkable from memory: the K9 arXiv number and DOI, and the K10 details.
* `LITERATURE_DB.md` was being modified while I reviewed it, so I reviewed the
  on-disk version.

**Positive finding to record.**
* The n=4 B₂ class table, expanded by orbit sizes, gives functions per cost
  {0:10, 1:60, 2:456, 3:2474, 4:10624, 5:24184, 6:25008, 7:2720}, sum 65536.
  This is exactly Knuth's TAOCP 7.1.2 per-function table (cited from memory;
  re-verify against the book before quoting).
* The claim "first six counts match the published partial table" can be
  upgraded once that is confirmed.

---

## Reproduction (throwaway scripts in `/tmp/claude-0/review/`)

| Script | Purpose |
|---|---|
| `t_proof.py` | Non-monotonicity table (S1); proof formats from glucose4 and cadical195 |
| `fuzz_drup.py`, `fuzz_drup2.py` | Differential fuzzing of drup_check (5000 cases) |
| `brute_var.cpp`, `brute_var3.cpp`, `cmp_unres.py` | Pruning ablation and unrestricted-basis enumeration (items 1, 2) |
| `slack.py`, `knuth.py`, `fs4.py`, `krw22.py` | M1 census, Knuth distribution, formula_sat at n=4, all-pairs KRW 2×2 |
| `h1_or.py` | OR-form H1 instances (S2) |
