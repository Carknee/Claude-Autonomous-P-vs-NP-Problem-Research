# Session 2 report (2026-12-01/02)

## Bottom line

* **P vs NP: unresolved. No candidate proof in either direction (Level 0).**
* Session 2 pushed the H1 thread past the "tight" case. H1 is the exact KRW
  statement for an outer AND/OR: `D(g ∧ g') = D(g ∨ g') = D(g) + 1`.
* It produced three short lemmas, all checked by an independent AI reviewer
  with no serious findings:
  * **Lemma T′** — Lemma T for depth-tight functions;
  * **Lemma R** — a read-once lower bound for caterpillars (AND-OR paths);
  * **Lemma S** — survival constraints, valid for every `g`.
* It also produced a new exact size-under-depth tool, a 3× faster version of
  the proof checker, and exhaustive or structured new instances of H1 far
  beyond 4 variables.
* All of this is finite, small-case evidence about one special case of the
  KRW conjecture. KRW itself would imply P ⊄ NC¹, not P ≠ NP.

## What was established (with evidence level)

| Result | Evidence | Status |
|---|---|---|
| `formula_sizedepth_sat.py`: exact `L_{≤d}(f)` | Agrees with the exhaustive closure on 904 n=3 pairs and 900 n=4 boundaries; the reviewer's own DP agrees too | Tool (validated) |
| Lemma T′ (hypothesis `L_{≤D}(g) ≥ 2^{D−1}`) | Written proof; AI review: correct | Level 2 (finite consequences), lemma reviewed by AI only |
| Lemma R (r-leaf formulas for `cat_r` have depth `r−1`) | Written proof (classical read-once uniqueness, specialised); AI review: correct, with an exhaustive check for r ≤ 8 | Reviewed by AI |
| Lemma S (survival constraints) | Written proof; exact CNF encoding, per-node self-test (16k checks) and the reviewer's own 420k checks | Reviewed by AI |
| H1 for `cat₈` and `cat₁₆` (16 and 32 variables in `G`), both forms | Lemma R + Lemma 1′ + explicit depth-4/5 formulas: **no SAT solver involved** | Human-checkable proofs |
| H1 for `cat₇`, both forms (the AND form was open after session 1) | Lemma S + DRUP, and Lemma T′ + DRUP | Certified |
| The 12 strictly slack m ≤ 4 instances refuted by Lemma S alone, ≈ 10× faster | DRUP | Certified (the instances were already certified in session 1) |
| `D(cat_r)` for r ≤ 16 (= 5 for 11 ≤ r ≤ 16) | SAT for r ≤ 11; split-identity construction plus monotonicity for 12–16 | Exact |
| `L_{≤5}(cat₁₁) = 14 < 16`: first strictly slack caterpillar | SAT (14 leaves); UNSAT at 13 with a verified 643 MB DRUP proof; `D(cat₁₁) ≥ 5` also certified | Certified (H1 for `cat₁₁` itself open) |
| Census of 5-variable functions with `D = 4` and slack | Exhaustive C++ enumeration (12 s), cross-checked at n = 4 | 363 NPN classes (320 depth-tight, 43 strictly slack) |
| **H1 for every g on ≤ 5 variables with D(g) ≤ 4**: all 363 census classes, both forms (726 instances) | Lemma S + DRUP (3 verified certificates per instance) + Lemma 1′ + session-1 certificates | **Done**; independent of Lemma T |
| k = 6 slack census: 716 classes; **H1 for all of them, both forms (1,432 instances)** | Exhaustive census; Lemma S + verified DRUP for every survival refutation; hypotheses from the census + solver assertions (not certified) | **Done** |
| Consequence (intermediate): H1 for every g with D(g) ≤ 4 except possibly g with exactly 7 essential variables | The rows above + Lemma 1′ + finiteness observation | Superseded by the next row |
| k = 7 slack census: 452 classes (pattern enumeration); **H1 for all of them, both forms (904 instances)** | Census tool reproduces k = 5, 6 and was independently re-derived by an adversarial reviewer; Lemma S + verified DRUP for all 904; hypotheses certified 452/452 | **Done** |
| **H1 for every non-constant Boolean function g with D(g) ≤ 4, any number of variables, both forms** | Finiteness observation + Lemma 1′ + the k ≤ 4, 5, 6, 7, 8 rows; every refutation and hypothesis DRUP-verified; independent of Lemma T/T′ | **Level 2** (rests on written Lemmas 1′, S, K, census completeness, CNF generators, DRUP checker; two AI reviews, no gap found; not formalised) |
| H1′ (two different functions of equal depth) for every pair on ≤ 4 variables | 2,432 instances, Lemma S + verified DRUP; D ≤ 3 by hand | Done (stress test) |
| **Lemma K**: H1 for every `g` with ≥ `2^{D(g)−1}` essential variables (all depths) | Short written proof (Lemma 1′ + read-once Kraft argument); gives the k = 8 case of `D ≤ 4` by hand; consistent with all 133 computed classes | Under AI review |
| Lemma S+ (root refinement) | Proof + self-test; helps for `cat₇` (AND root impossible), not for `cat₁₁` | Not yet reviewed |
| Lemma S positive control | 12/12 SAT at depth D+1 with verified formulas | Done (closes review item m7) |
| Partial-function H1 (promise problems) | Exhaustive m ≤ 3, 500 random m = 4: holds; but the naive induction via partial functions does not close (A2b Attempt 5) | Data + negative observation |
| H1 for the 133 read-once 8-variable classes with `D = 4` (both forms) | Lemma T′ + DRUP (all verified), and independently Lemma S + DRUP (266/266 verified) | **Done**; independent of Lemma T′ |
| Finiteness: "H1 for all `g` with `D(g) ≤ D₀`" is a finite check over `≤ 2^{D₀−1}` essential variables | One-paragraph argument (A2b) | Observation |
| DRUP checker v2 (applies deletions) | Subset-soundness argument; new tests; focused AI review requested | Tool |

## What failed / was found wrong (kept on purpose)

* **The first survival self-test was weak.** It effectively tested the
  important direction in only 28 of 300 trials (review finding M1).
  Rewritten.
* **The first Kraft-rule implementation was wrong** (inverted inequality).
  It caused an infinite loop, not a wrong result, and was caught before any
  run.
* **Lemma S did not get to g1/g2 (D = 5) in the first, unfair test.** That run
  was stopped while still certifying a hypothesis under heavy CPU contention.
  A later retry with a free core refuted all four instances with verified
  certificates (`results/log_h1_survival_d5_final.txt`), so H1 for m ≤ 4 no
  longer depends on Lemma T.
* **The split construction cannot reach depth 6 for `cat₃₂`.** So the SAT-free
  caterpillar family stops at `cat₁₆` with the current construction.
* **Two literature sources could not be read:** arxiv.org (blocked) and
  bonndoc.ulb.uni-bonn.de (not resolvable). This covers the AND-OR path
  optimum-depth tables of Brenner–Hermann–Silvanus.

## Blockers (unchanged unless noted)

* **Lean:** installation refused by the session permission policy.
* **arXiv:** arXiv:2611.36230 and the AND-OR path papers are unread
  (network policy).

## Recommended next steps

1. ~~Finish the D ≤ 4 programme~~ **done.** Next: independent review of the
   whole D ≤ 4 chain; Lean formalisation of Lemmas 1′ and S when permitted.
2. Extend Lemma S with further valid constraints for the strictly slack case
   (e.g. per-root-child survival bounds), or find a human proof for the 43 +
   6 strictly slack classes.
3. Settle `cat₁₂–cat₁₅` (exact `L_{≤5}`; Lemma S tests on 24–30 variables).
4. Read the AND-OR path literature (optimum depths and formula sizes) when
   network access allows.
5. Formal verification (Lean) of Lemmas 1′, R, S once permitted.
