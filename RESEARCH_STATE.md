# RESEARCH_STATE

_Last updated: 2026-12-01, end of session 1 (no runs in progress)._

## 0. One-paragraph summary

P vs NP remains **open**; this project has **no candidate resolution**
(Level 0 for the main question). Session 1 built a validated and
adversarially reviewed computational laboratory (exact circuit size, exact
formula depth/size, three independent closure programs, a brute-force
circuit enumerator, an independent strict DRUP proof checker), reproduced
known small-case results, and opened an exact study of the KRW composition
conjecture. The main new thread is **H1** — `D(g ∧ g') = D(g) + 1`, the exact
form of KRW for outer AND — with partial proofs, a negative result about
counting proofs, a new structural lemma (Lemma T) for the tight case, and H1
settled for every function on ≤ 4 variables (both forms); plus a combinatorial
reformulation of "cross" hard cores. The KRW defect search found defect 0 for
all 116 compositions with k, m ≤ 3 tested (solver results, not certified).

## 1. Objectives

* Primary (long-term): a rigorous proof of P = NP or of P ≠ NP, pursued
  without bias toward either answer.
* Operational: verified intermediate results, honest negative results,
  reusable verified tooling; never overstate.

## 2. Current research direction

* **A2/A2b — KRW composition, exact small cases; H1** (main active thread).
* **A1 — exact circuit complexity** (infrastructure; validated).
* See `ROADMAP.md` for all directions and priorities.

## 3. Most promising approaches (relative, not absolute)

Nothing in sight resolves P vs NP. For verifiable output: (i) settle H1 for
small `g` (done for m ≤ 4) and look for a general structural
proof (Lemma T covers the tight case) (counting is provably insufficient; the cross/"doubly redundant
formula" reformulation is the current lead); (ii) find or rule out small
compositions with positive defect (none among the 116 with k, m ≤ 3; next:
k or m = 4).

## 4. Completed work

| Item | Where | Verification |
|---|---|---|
| Foundations, barriers notes (corrected after review) | `mathematics/` | Reference material |
| Literature DB with per-entry verification status | `literature/LITERATURE_DB.md` | Partially web-verified |
| Exact circuit-size SAT tool (B₂, U₂) + lower-bound certification for **every** s < s₀ | `tools/circuit_sat.py`, `tools/certify.py` | Agrees with brute force on all n=3 classes (both bases) and all n=4 B₂ classes for sizes ≤ 6 |
| Brute-force circuit enumerator | `tools/brute_circuits.cpp` | Pruning soundness proved in header; reviewer confirmed |
| Exact formula-depth SAT tool (CEGAR, optional lex symmetry breaking) | `tools/formula_sat.py` | Agrees with `depth_closure` on all 221 non-constant 4-input NPN classes (both symmetry-breaking modes) |
| Closure programs: depth, size, size-under-depth (n ≤ 4) | `tools/*_closure.cpp` | Mutually consistent on all 65,534 non-constant 4-input functions |
| Strict DRUP proof checker | `tools/drup_check/` | Controls + 6 malformed-input attacks rejected; reviewer: 5000 random cases agree with naive checker |
| Khrapchenko lower-bound tool | `tools/khrapchenko.py` | Reproduces L(XOR_n) ≥ n² |
| n=4 B₂ exact table | `experiments/circuit_size/results/npn_n4_B2.json` | Class distribution {0:2,1:2,2:5,3:20,4:34,5:75,6:72,7:12}; per-function {10,60,456,2474,10624,24184,25008,2720}; **independently confirmed for every one of the 65,536 functions** by exhaustive enumeration of all ≤ 7-gate circuits |
| KRW sweep k=2,m=2 | `results/krw_k2_m2.json` | 8/8 defect 0 |
| KRW sweep k=2,m=3 | `results/krw_k2_m3.json` | 38 exact with defect 0; XOR₂∘XOR₃: defect 0 by Khrapchenko (D = 6); XOR₂∘EXACT1₃: defect 0 (solver UNSAT at depth 5 after 105 min; not certified) |
| KRW sweep k=3,m=2 | `results/krw_k3_m2.json` | 63 exact with defect 0; 5 timeouts (all f∘XOR₂ with D(f)=4); XNOR₃∘XOR₂ ≅ XOR₆ defect 0 by Khrapchenko; EXACT1₃∘XOR₂, 00101001∘XOR₂, 01101000∘XOR₂, 01101011∘XOR₂: defect 0 (solver UNSAT at depth 5 after 56 / 85 / 38 / 115 min, `results/open_defect_cases.json`; not DRUP-certified). **All 68 decided, all δ = 0** |
| H1, AND form, all 221 full-support classes m ≤ 4 | `results/and_of_copies_M4.json` | 187 automatic (Lemma 1), 32 solver-UNSAT, 2 timeouts (the D=5 classes) |
| H1, OR form, all 221 full-support classes m ≤ 4 | `results/and_of_copies_M4_OR.json` | 187 automatic, 32 solver-UNSAT, 2 timeouts (same D=5 classes) |
| **H1 DRUP certificates** | `results/certificates_h1_M4.json` | **64/64 VERIFIED** (all D ≤ 4 slack instances, both forms); only the 4 D=5 instances lack certificates |
| **Lemma T** (tight case `L(g) = 2^{D−1}`; proof in A2b) | `lemma_t_check.py`, `results/lemma_t_check.json`, `agents/review_lemma_T.md` | Proves 13 instances by a human-readable argument + closure tables: 12 (10 with D=4, 2 with D=3) confirm DRUP results independently; **1 new: H1 OR form for the D=5 class g1**. Proof passed independent adversarial review |
| Adversarial review + responses | `agents/` | 3 serious/moderate + 10 minor findings, all addressed |

## 5. Active investigations

* H1 for the two D=5 slack classes (`g1 = 0001011001101001`, weight ∈ {0,2};
  `g2 = 0001011011101001`), AND and OR forms, with the sound 16/16 leaf-split
  constraint (`h1_depth5_cases.py`).
* Cross hard cores (`h1_cross_core.py`): 64/68 instances done, cross suffices
  in 49.

## 6. Failed approaches / negative results

* **H1 proof attempts 1–3** (A2b §3): path/restriction structure (only a
  partial lemma), saving the first KW bit (partitions need not contain full
  rows), root case analysis (no contradiction).
* **Attempt 4 — refined counting is provably insufficient:** for all 34
  slack classes, `L_{≤D(g)}(g) = L(g) ≤ 2^{D(g)−1}` (exhaustive), so no
  leaf-counting argument of the Lemma 1′ type explains any non-trivial H1 case
  with m ≤ 4.
* **Cross hard cores are not universal:** for some slack classes no tested
  cross forces depth D(g)+1.
* **Operational:** n=4 U₂ circuit table stopped (too slow without symmetry
  breaking); SAT at depth ≥ 5 on ≥ 6 variables frequently times out
  (XOR₆ at depth 5 is UNSAT by Khrapchenko but not provable by our SAT setup
  within 10 min).
* **Bugs found and fixed:** non-monotone circuit CNF used as if monotone in a
  certificate claim; H1 initially tested in AND form only; checker parser
  accepted malformed input; timeouts not enforced inside CaDiCaL solves. None
  produced a wrong reported number.

## 7. Important mathematical findings (this project; none claimed novel)

* **Lemma 1:** `L(f(g,h)) ≥ L(g) + L(h)` for non-constant `g, h` on disjoint
  variables and `f` depending on both inputs; equality for AND/OR. Hence
  `D(g ∧ g') ≥ 1 + ⌈log₂ L(g)⌉`.
* **Lemma 1′:** H1 holds whenever `L_{≤D(g)}(g) > 2^{D(g)−1}`.
* **Claim A (partial structure):** any depth-`D(g)` formula for `g ∧ g'`
  would contain, for each restriction, a full-depth leaf whose path-siblings
  all survive the restriction.
* **Proposition C:** the cross `C(a,a)` forces depth `> d` iff `g` has no
  depth-`d` "doubly redundant" formula (two disjoint leaf sets, each
  sufficient when the other is frozen at `a`).
* **Census:** `D − ⌈log₂ L⌉ ∈ {0,1}` for all non-constant functions with
  n ≤ 4; exactly 34 NPN classes have slack 1.
* **Trivial defect example:** `D(AND₃ ∘ AND₅) = D(AND₁₅) = 4 < 2 + 3`, so
  exact additivity fails for k = 3 (rounding of ⌈log₂·⌉); H1 (k = 2) is
  special because `⌈log₂ 2a⌉ = 1 + ⌈log₂ a⌉`.

## 8. Unresolved questions

* H1 in general (any proof must go beyond counting; Lemma T shows how
  tightness + decomposition structure can replace counting). For m ≤ 4 it is
  settled (see completion levels below).
* ~~Is `D(XOR₂ ∘ EXACT1₃)` equal to 5 or 6?~~ Settled: 6 (solver, 105 min).
  KKN partition-LP column generation (`tools/kkn_lp.py`) did not converge in
  15 min (verified bound only 5.77; LP still at 95.9). Next: exploit the
  S₃×S₃×Z₂ symmetry to shrink the LP.
  (Khrapchenko: L ≥ 26.46, so 5 ≤ D ≤ 6; SAT at depth 5 timed out after 1 h.
  Plan: a stronger rigorous size bound — e.g. the Karchmer–Kushilevitz–Nisan
  partition LP via column generation — showing L > 32 would give D = 6; or a
  multi-hour SAT run.)
* Which `g` admit doubly redundant depth-`D(g)` formulas?
* Is the defect `D(f)+D(g)−D(f∘g)` always ≤ 1?
* Formula-size analogue `L(f∘g)` vs `L(f)L(g)` (A3, not started).
* Is H1 known? (arXiv:2611.36230 unread; KRW 1995 not checked.)

## 9. Current experiments (at time of writing)

| Experiment | Script | Status |
|---|---|---|
| H1 OR sweep | `and_of_copies.py 4 1800 1 OR` | **done**: 187 automatic, 32 UNSAT, 2 timeouts |
| H1 D=5 cases | `h1_depth5_cases.py 3600`, then `h1_depth5_structured.py` | **done**: plain encoding timed out; Lemma-T-constrained CNFs UNSAT + DRUP-verified |
| Cross hard cores | `h1_cross_core.py 60` | stopped at 64/68 (results in `h1_cross_core_final.json`) |
| Caterpillar r=7,8 | `caterpillar_h1.py 7 8 2400` | **done**: r=7 OR holds (14 vars); r=7 AND undecided; r=8 AND/OR: timeouts with the plain encoding, **UNSAT + verified DRUP with Lemma T constraints** (16 vars) |
| KRW k=3,m=2 | `krw_small.py 3 2 1200 1` | **done**: 63 exact δ=0, 5 timeouts |
| XOR₂∘EXACT1₃ | `open_case_xor_exact1.py 3600` | timeout after 3608 s; then settled by `open_defect_cases.py` (D = 6, 105 min) |
| Last 5 KRW cases | `open_defect_cases.py` (lex_sb, 7200 s each) | **done**: all D = 6, δ = 0 (38–115 min each) |
| Brute force n=4 B₂ ≤ 7 | `brute_circuits 4 7 B2` | **done** (7341 s): full agreement |

## 10. Known limitations

* All computations are finite and small (≤ 16 variables); they cannot imply
  asymptotic statements.
* Results on > 4 variables rest on the SAT encodings alone (validated on
  n ≤ 4); DRUP certificates exist only where stated.
* Literature DB entries marked `BK` need bibliographic re-verification.

## 11. Next recommended actions

1. Generalise Lemma T beyond the tight case, or search for an H1
   counterexample among non-tight functions on 5–6 variables.
2. Read arXiv:2611.36230 and KRW 1995 (needs arxiv access or another source).
3. Study doubly redundant formulas (Proposition C) for structured families.
4. Start A3 (formula size of compositions).
5. Re-run the n=4 U₂ table with symmetry breaking.

## 12. Session-specific blockers

* **Lean 4 installation refused** by the session permission classifier.
  Minimum intervention: allow installing elan/Lean, or an environment with Lean.
* arxiv.org and Semantic Scholar APIs blocked by network policy.
* (Resolved) GitHub push was refused with 403 early in the session; access was
  restored and all commits are pushed.

## Completion levels (from the research brief)

Level 0 exploration · Level 1 preliminary · Level 2 verified intermediate ·
Level 3 candidate resolution · Level 4 mathematically established (awaiting
external review) · Level 5 independently validated. **Main question: Level 0.**
H1 (finite, m ≤ 4, both forms, all g): holds in every case — **Level 2**
(verified intermediate result). All but 4 instances are machine-checked
independently of Lemma T; the 4 instances g1 OR, g1 AND, g2 AND, g2 OR also
rely on Lemma T (written proof; passed independent adversarial AI review; not
machine-checked; no human expert review).
