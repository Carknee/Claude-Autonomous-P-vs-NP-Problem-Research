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
