# Research Log

## Session 1 — 2026-12-01

**Start state.** Repository `Carknee/Claude-Autonomous-P-vs-NP-Problem-Research`
(public) contained only `README.md` (initial commit `fdd24c1`). Working branch
`claude/p-vs-np-research-nb4u5g`. Nothing to preserve beyond the README
tagline (kept verbatim in the new README).

**Environment.** 4 cores, 15 GB RAM. Installed python-sat, z3-solver, sympy,
scipy, networkx. Lean install refused by permission policy (see blockers).
arXiv / Semantic Scholar APIs blocked; web search available.

**Literature checks (web search, this session).** KRW status (open; known for
inner XOR — Håstad; inner universal relation — EIRS/HW, GMWW; strong
composition — Meir FOCS 2023; Chukhin–Kulikov–Mihajlin STACS 2025);
Li–Yang 3.1n bound; Schnorr 3(n−1) for XOR over U₂; partial n=4 B₂ cost
distribution (Soeken et al. 2017). No prior SAT-based exact-depth KRW
experiments found in a quick search (this is **not** a novelty claim).

**Cycle 1 — infrastructure.** Built and validated:
circuit_sat (SAT), brute_circuits (exhaustive), formula_sat (SAT+CEGAR),
depth_closure/size_closure (exhaustive), drup_check (proof checker).
Cross-validation: 0 mismatches (details in RESEARCH_STATE §4).

**Cycle 2 — KRW sweep.** k=2,m=2: all defects 0. k=2,m=3: first 38/40 done,
all defects 0; two compositions with XOR outer and depth-4 inner pending.

**Cycle 3 — depth/size slack.** Computed `D − ⌈log₂ L⌉` for all NPN classes
n ≤ 4: values in {0,1}; 1 slack class at n=3, 34 at n=4. Proved Lemma 1
(size additivity), reducing H1 to slack classes.

**Cycle 4 — adversarial review.** An independent agent tried to break every
tool and claim. Findings reproduced by the main session before acting:
S1 exactly-s circuit CNF is not monotone in s (single-s certificates are not
lower bounds) → `certify_circuit_lower_bound` certifies all s < s₀;
S2 H1 tested only in AND form → OR form added; S3 checker parser accepted
malformed input (VERIFIED on a satisfiable file with a `%` line) → strict
parser + 6 attack tests; 10 minor issues fixed. Separately found: CaDiCaL in
PySAT has no `interrupt()`, so time limits were unenforced inside solves →
conflict-budget loop. No reported number was wrong.

**Cycle 5 — GitHub.** Pushes failed with 403 for the first ~1.5 h (Claude
GitHub App lacked write access); a git bundle was sent to the user as a
backup. Access was restored during the session; all commits pushed.

**Cycle 6 — H1 deepening.**
* OR-form sweep: 187 automatic, 32 UNSAT, 2 timeouts (same as AND form).
* 64/64 DRUP certificates VERIFIED for all D ≤ 4 slack instances (both
  forms). H1 now verified for every g on ≤ 4 variables except two D=5
  classes (1 h runs with an extra sound 16/16 leaf-split constraint time out).
* Size-under-depth closure: Lemma 1′ explains none of the 34 slack classes
  (negative result: counting is insufficient).
* Cross hard cores: the glued-at-a-point partial function already forces
  depth D+1 in most (not all) instances; Proposition C reformulates this as
  the absence of "doubly redundant" depth-D formulas.
* Caterpillars: D(cat_r) has slack ≤ 1 for r ≤ 9; H1 holds for cat₇ in OR
  form (14 variables); cat₇ AND and cat₈ AND timed out.

**Cycle 7 — KRW sweeps and lower-bound tools.** k=3,m=2: 63 exact defect 0,
5 inner-XOR timeouts. Five compositions remain undecided between defect 0
and 1 (XOR₂∘EXACT1₃ and four f∘XOR₂ with D(f)=4). New tools: Khrapchenko
bound; exactly-verified KKN fractional-partition LP bound (stronger than
Khrapchenko, e.g. L(XOR₃) = 10 exactly) — too slow to converge on 6-variable
instances in 15 min. Lex child-order symmetry breaking for the depth SAT
encoding (validated; ~2× faster on tested instances). n=4 B₂ circuit table
independently confirmed for all 65,536 functions (brute force ≤ 7 gates).

**Strategic reassessment (end of session 1).** No progress on P vs NP itself,
as expected; the session produced verified infrastructure and a precise
finite sub-question (H1) with a mostly verified finite range and evidence
that counting-based proofs cannot settle it. The H1 thread remains the most
promising source of a verifiable small theorem; the KRW defect search found
nothing at k, m ≤ 3 (five cases open). Continue H1 (D=5 cases; structural
proof via Proposition C), resolve the five open defect cases with stronger
lower bounds (symmetry-reduced KKN LP), and start A3.

**Cycle 8 — Lemma T and the end of H1 for m ≤ 4.** Analysing why the D=5
instances resist SAT led to Lemma T (tight case `L(g) = 2^{D−1}`): any
depth-D formula for `g ∧ g'` must be a complete tree with no absorption on
x-/y-paths, both root children mixed, and an AND root, which forces a cheap
AND-decomposition of g. Consequences: (i) a decomposition search over the
closure tables proves 13 instances, including the previously open OR form of
g1 (D=5); (ii) the proof's necessary conditions, added to the SAT encoding,
refute the last three D=5 instances in ≈ 15 s each (DRUP-verified), and also
the 16-variable caterpillar instances. Independent adversarial review: Lemma T
correct; one miscount and two cosmetic omissions fixed. **H1 now holds for
every g on ≤ 4 variables, both forms (Level 2).** Five KRW defect cases remain
open; 2-hour parallel runs launched.

**Cycle 9 — last KRW cases.** The 2-hour runs settled all five open defect
cases: XOR₂∘EXACT1₃, EXACT1₃∘XOR₂, 00101001∘XOR₂, 01101000∘XOR₂ and
01101011∘XOR₂ all have D = 6, δ = 0 (solver UNSAT at depth 5 after 38–115
min; not DRUP-certified). All 116 compositions with k, m ≤ 3 tested have
δ = 0. End of session 1; no runs in progress.

## Session 2 — 2026-12-01/02

**Cycle 1 — size under a depth constraint; Lemma T′.** New tool
`tools/formula_sizedepth_sat.py` computes `L_{≤d}(f)` exactly (SAT + CEGAR).
It agrees with the exhaustive closure on all 904 n = 3 pairs and 900 n = 4
boundary checks. Lemma T only uses `L(g)` through two restriction facts that
also hold for `L_{≤D}(g)`, which gives Lemma T′ (depth-tight case). It is
strictly more general beyond 4 variables: `cat₇` has `L = 7` but
`L_{≤4} = 8`.

**Cycle 2 — caterpillars (AND-OR paths).** Lemma R: an `r`-leaf formula for
`cat_r` has depth `r − 1` (read-once uniqueness, specialised). With Lemma 1′
it settles H1 for `cat₈` and `cat₁₆` without any SAT solver (16 and 32
variables in `G`). A split identity gives explicit depth-5 formulas for
`11 ≤ r ≤ 16`; it reaches only depth 7 at `r = 32`, so the SAT-free family
stops at `cat₁₆`. `cat₇` (both forms) settled via Lemma T′ + DRUP.

**Cycle 3 — Lemma S (survival constraints) and review.** For every `g`, any
depth-`D` formula for `G` has both root children mixed, and at every anchor
at least `L_{≤D}(g)` x-leaves survive constant propagation. This is valid
without any tightness assumption and has an exact CNF encoding. It refutes the
12 strictly slack m ≤ 4 instances about 10× faster than the plain encoding,
and both `cat₇` forms. An independent adversarial AI review found no serious
issues. It found one moderate issue: the survival self-test was much weaker
than described (M1). The self-test was rewritten (16k per-node checks), and
the 8 minor findings were all fixed.

**Cycle 4 — proof checking at scale.** DRUP checker v2 applies deletions
(subset-soundness argument; about 3× faster) and passed a focused review. It
verified the 643 MB proof of `L_{≤5}(cat₁₁) ≥ 14` in 19 min. `cat₁₁` is the
first strictly slack caterpillar. H1 for it stays **open**: Lemma S with 40
anchors per side timed out after 2.3 h. `cat₁₅`: "≤ 16 leaves at depth 5?"
timed out after 3 h.

**Cycle 5 — the finiteness observation and the D ≤ 4 programme.** If
`L_{≤D}(g) > 2^{D−1}`, Lemma 1′ gives H1. Otherwise `g` has
`≤ 2^{D−1}` essential variables. So "H1 for all `g` with `D(g) ≤ 4`" is a
finite check over `k ≤ 8` essential variables. The cases:
* `k = 5`: exhaustive census of 363 NPN classes; 726/726 instances refuted by
  Lemma S with three verified certificates each.
* `k = 6`: 64-bit census of 716 classes; 1,432/1,432 refuted; hypotheses
  certified 716/716.
* `k = 8`: exactly the read-once functions of read-once depth 4 (133 classes);
  all refuted via Lemma T′ + DRUP, with Lemma S cross-checks.
* Lemma S retried on the four m = 4, D = 5 instances (`g1`, `g2`): all
  refuted with verified certificates. **H1 for m ≤ 4 no longer depends on
  Lemma T.**

**Cycle 6 — k = 7 by pattern enumeration.** A closure over all 7-input
functions is too large. The new `tools/slack_census_patterns.cpp` enumerates
formula patterns (shape × gates × restricted growth string × polarities),
then reduces to NPN classes by orbit enumeration. It reproduces the k = 5
and k = 6 censuses exactly and finds 452 classes at k = 7 (45 with
`L_{≤4} = 7`, 407 with `L_{≤4} = 8`).

**Cycle 7 — H1 for every g with D(g) ≤ 4.**
* *Census review.* An independent adversarial review re-derived the k = 7
  census with unrelated code: all 452 classes, values and orbit sizes agree,
  and no class is missing. It found 4 minor documentation issues, all fixed
  or tracked.
* *k = 8.* The Lemma S certificates are complete (266/266), so k = 8 no
  longer depends on Lemma T′.
* *k = 7.* All 904 instances are UNSAT with verified certificates (mean
  84 s, maximum 25 min). The hypotheses are certified 452/452. A merge
  verifier re-checks every class (0 problems).
* **Together with k ≤ 6, k = 8 and the finiteness observation: H1 holds for
  every Boolean function `g` with `D(g) ≤ 4`, with any number of variables,
  in both forms.** This is Level 2: machine-checked modulo the written
  Lemmas 1′ and S, not formalised, no human review, novelty unknown.

**Cycle 8 — stress tests and limits.**
* *H1′ (two different functions of equal depth).* It holds for every pair
  of functions on ≤ 4 variables: 2,432 certified instances, and depth ≤ 3
  by hand. Within this range H1 does not use that the copies are equal.
* *Lemma S+ (root refinement).* It is valid and self-tested, and makes the
  AND root impossible for `cat₇`. It gives nothing for `cat₁₁`
  (`ℓ_∧ = ℓ_∨ = 14`), so `cat₁₁` stays open.
* *Partial-function H1.* It holds exhaustively for m ≤ 3 and on 500 random
  m = 4 cases. But the naive induction through partial functions does not
  close: an AND of parts with unequal depths is not determined by the
  depths (`D(x ∧ y₁ ∧ (y₂ ∨ y₃)) = 2` but `D(x ∧ (y₁ ∨ y₂y₃)) = 3`).
  Recorded as a failed route (A2b, Attempt 5).
