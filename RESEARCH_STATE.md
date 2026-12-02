# RESEARCH_STATE

_Last updated: 2026-12-02, session 2 (in progress; see §9 for running jobs)._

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
**Session 2** went beyond the tight case: Lemma T′ (hypothesis on
`L_{≤D}(g)` instead of `L(g)`), Lemma R (read-once lower bound for
caterpillars/AND-OR paths) and Lemma S (survival constraints, valid for every
`g`), all reviewed by an independent AI agent (no serious findings). New
consequences: H1 for the caterpillars `cat₇`, `cat₈`, `cat₁₆` (the latter two
SAT-free). The headline result: through a finiteness observation (only
`≤ 8` essential variables matter at depth 4) and exhaustive censuses for
k = 5, 6, 7, 8 essential variables, **H1 holds for every Boolean function
`g` (non-constant) with `D(g) ≤ 4`, with any number of variables, in both
forms.** Every refutation and every hypothesis is DRUP-verified, and the
result is independent of Lemma T/T′. It is Level 2. It rests on:
* the short written Lemmas 1′, S and K;
* the completeness of the census enumerators (cross-checked; independently
  re-derived by reviewers for k = 5, 6, 7);
* the correctness of the CNF generators (exactness-tested);
* the DRUP checker.

It is not formalised and has had no human expert review.
Stress tests:
* H1′ holds for every pair of equal-depth functions on ≤ 4 variables, so
  within that range H1 does not depend on the two copies being equal.
* Partial-function H1 holds for all m ≤ 3 and on 500 random m = 4 cases.

The naive induction through partial functions does not close (A2b,
Attempt 5). This is finite evidence about one special case of KRW, not
progress on P vs NP.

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
| **Session 2:** size-under-depth SAT tool `L_{≤d}` | `tools/formula_sizedepth_sat.py`, `tools/validation/` | 904 n=3 pairs + 900 n=4 boundaries vs closure: 0 mismatches; reviewer's own DP agrees |
| **Lemma T′, Lemma R, Lemma S** (A2b, "Session 2") | `agents/review_session2_adversarial.md` | Written proofs; AI review: correct (no serious findings; 1 moderate + 8 minor, all addressed) |
| Lemma S refutations: 6 strictly slack m ≤ 4 classes × 2 forms; `cat₇` both forms | `h1_survival.py`, `results/h1_survival.json` | All UNSAT with verified DRUP; reviewer reproduced all 14 with an independent encoding |
| Caterpillars | `caterpillar_*.py`, `results/caterpillar_*.json`, `h1_structured.json` | `D(cat_r)` for r ≤ 16 (= 5 for 11 ≤ r ≤ 16); H1 for `cat₇` (Lemma S/T′ + DRUP), `cat₈` and `cat₁₆` (Lemma R + Lemma 1′, no SAT); `L_{≤5}(cat₁₁) = 14` (strictly slack) |
| 5-variable slack census (D = 4) | `tools/slack5_census.cpp`, `results/slack5_census.txt` | Exhaustive: 363 NPN classes (320 depth-tight, 43 strictly slack); cross-checked at n = 4 against the closure data |
| **H1 for every g on ≤ 5 variables with D(g) ≤ 4 (both forms)** | `h1_census5.py`, `results/h1_census5_final.json`, A2b | All 726 census instances UNSAT under Lemma S; 3 verified DRUP certificates each; with Lemma 1′ and the session-1 m ≤ 4 certificates this covers every such g. Independent of Lemma T |
| k = 6 slack census | `tools/slack_census64.cpp`, `results/slack6_census.txt` | 716 NPN classes (656 / 54 / 6 with L_{≤4} = 8 / 7 / 6) |
| H1 for every g with D(g) ≤ 4 and ≠ 7 essential variables (intermediate; superseded below) | `h1_census6_final.json`, `h1_readonce8_final.json`, A2b | k = 6: 1,432/1,432 UNSAT (survival certificates verified). k = 8: 133/133 classes UNSAT (Lemma T′ + DRUP) |
| k = 7 slack census | `tools/slack_census_patterns.cpp`, `results/slack7_census.txt` | 452 NPN classes (407 / 45 with L_{≤4} = 8 / 7); tool reproduces k = 5, 6 exactly; independently re-derived by the adversarial review (`agents/review_k7_census.md`) |
| **H1 for every g with D(g) ≤ 4 (any number of variables, both forms)** | `h1_census7_final.json`, `hyp_census7_final.json`, `h1_readonce8_lemmaS_final.json`, A2b "Result (session 2)" | k = 7: 904/904 UNSAT with verified certificates, hypotheses certified 452/452; k = 6 hypotheses certified 716/716; k = 8 Lemma S certificates 266/266. Merged k = 6, 7 outputs re-checked by `verify_census_results.py` (0 problems); k = 5, 8 checked by the second reviewer's scripts. k = 8 also by hand (Lemma K). Second adversarial review of the whole chain: no serious/moderate findings (`agents/review_D4_chain.md`). Independent of Lemma T/T′ |
| H1′ for every pair of equal-depth functions on ≤ 4 variables | `h1_pairs.py`, `results/h1_pairs_*_final.json` | 1,800 + 624 (D = 4) + 8 (D = 5) instances, all UNSAT with verified certificates; hypotheses certified; D ≤ 3 by hand |
| Lemma S+ (root refinement) | `h1_survival_plus.py`, A2b | Proof; encoding self-test (400 trees); `cat₇`: AND root impossible (certified); no help for `cat₁₁` (`ℓ_∧ = ℓ_∨ = 14`) |
| Partial-function H1 | `partial_h1.py`, `results/partial_h1_*.json` | Holds for all 10 + 224 NP classes (m = 2, 3) and 500 random m = 4 cases, both promise variants |
| DRUP checker v2 (deletions applied) | `tools/drup_check/`, `test_tools.py` | Sound by subset argument; ≈ 3× faster; new deletion tests + old attack tests pass |

## 5. Active investigations

* ~~H1 for the k = 6 slack census~~ **done:** all 1,432 instances are UNSAT
  with verified survival certificates (`results/h1_census6_final.json`).
  (At that point only `g` with exactly 7 essential variables remained; that
  case was closed later in session 2.)
* ~~Lemma S retry on `g1`, `g2`~~ **done:** all 4 instances are UNSAT with
  every certificate verified. **H1 for m ≤ 4 is now independent of Lemma T.**
* ~~k = 6 hypothesis certificates~~ **done:** 716/716 verified.
* ~~Lemma S certificates for k = 8~~ **done:** all 266 verified; k = 8 is
  now independent of Lemma T′ (`results/h1_readonce8_lemmaS_final.json`).
* ~~Read-once k = 8 batch~~ **done:** all 133 classes, both forms, UNSAT
  (Lemma T′ + DRUP; Lemma S solver cross-check). `results/h1_readonce8_final.json`.
* **`cat₁₁` (strictly slack, 22 variables in `G`)**: **open**. The
  hypotheses are certified (`results/cat11_hypotheses.json`): `D(cat₁₁) ≥ 5`,
  and `L_{≤5}(cat₁₁) ≥ 14` (643 MB proof, verified by checker v2 in 19 min).
  The Lemma S test with 40 anchors per side timed out on the AND form after
  2.3 h of solving; the OR form was stopped. Needs stronger valid constraints
  or more anchors.
* **`cat₁₅`: open.** "`L_{≤5}(cat₁₅) ≤ 16`?" timed out after 3 h. Lemma R
  gives `≥ 16`, the construction `≤ 23`.
* ~~**H1′ (two-function H1)**~~ **done for ≤ 4 variables:** it holds for
  every pair of equal-depth functions on ≤ 4 variables, in both forms and
  for all output polarities.
  * Depth 4: 1,800 + 624 instances. Depth 5: 8 instances. All are Lemma S +
    verified DRUP, with certified hypotheses.
  * Depth ≤ 3: counting plus a read-once Kraft argument.
  * See A2b "H1′".
* **H2 (exact KRW for outer XOR₂; `approaches/A2c_H2_xor_of_two_copies.md`):**
  holds for all `g` on ≤ 3 variables (8 classes certified via Lemma S for XOR
  + DRUP, XOR₃ by Khrapchenko, EXACT1₃ by an uncertified session-1 run; a
  certifying retry is running). On m = 4, the classes with `D(g) ≤ 3` are
  running. Counting never decides H2, and the survival constraint is much
  weaker than for AND/OR.
* Session-1 leads kept open: cross hard cores (64/68 done, cross suffices in
  49); doubly redundant formulas (Proposition C).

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
* **Lemma T′ (session 2):** Lemma T with hypothesis `L_{≤D}(g) ≥ 2^{D−1}`
  (strictly more general beyond m ≤ 4: `cat₇` has `L = 7`, `L_{≤4} = 8`).
* **Lemma R (session 2):** every `r`-leaf formula for the caterpillar `cat_r`
  has depth `r − 1`; hence `L_{≤d}(cat_r) ≥ r + 1` for `d < r − 1`, and H1
  holds (Lemma 1′) for `cat_{2^k}` whenever `D(cat_{2^k}) = k + 1`
  (true for k = 2, 3, 4).
* **Lemma S (session 2):** for any `g`, any depth-`D(g)` formula for `g ∧ g'`
  has both root children mixed and, at every anchor, ≥ `L_{≤D}(g)` leaves that
  survive constant propagation. Encoded exactly in SAT; ≈ 10× faster than the
  plain encoding on the strictly slack m ≤ 4 classes.
* **Lemma K (session 2):** H1 holds for every `g` with at least
  `2^{D(g)−1}` essential variables, at every depth. If there are more than
  `2^{D−1}`, Lemma 1′ applies. With exactly `2^{D−1}`, `g` is read-once
  with read-once depth `D`, and a Kraft computation on the unique read-once
  tree of `g ∧ g'` gives depth `> D`. It settles the k = 8 part of `D ≤ 4`
  by hand.
* **Lemma S+ (session 2):** if the root of such a formula is `op`, at least
  `ℓ_op(g)` survive, where `ℓ_op(g)` is the least number of leaves of a
  depth-`D` formula for `g` with an `op` root. So the root type is excluded
  when `ℓ_op > 2^{D−1}`; for `cat₇` the root would have to be OR in both
  forms (certified). It helps only where the two root types differ in cost.
  It does not help for `cat₁₁` (`ℓ_∧ = ℓ_∨ = 14`).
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
| *Session 2* | | |
| k = 5 slack census + H1 | `slack5_census.cpp`, `h1_census5.py` | **done**: 363 classes, 726/726 UNSAT, all certificates verified |
| k = 6 slack census + H1 + hypotheses | `slack_census64.cpp`, `h1_census.py`, `certify_census_hyp.py` | **done**: 716 classes, 1,432/1,432 UNSAT, 716/716 hypotheses certified |
| k = 8 read-once batch | `h1_readonce8.py` | **done**: 133 classes, both forms UNSAT (Lemma T′ + DRUP) |
| Lemma S certificates for k = 8 | `certify_readonce8_lemmaS.py` | **done**: 266/266 verified |
| k = 7 slack census | `slack_census_patterns.cpp 7` | **done**: 452 classes (validated by reproducing k = 5, 6) |
| k = 7 H1 check | `h1_census.py results/slack7_census.txt 7 {0,1,2} 3 --no-hyp-cert` | **done**: 904/904 UNSAT, all certificates verified (`h1_census7_final.json`) |
| Lemma S positive control (depth D+1, no (c)) | `h1_survival.py control` | **done**: 12/12 SAT with verified formulas |
| `cat₁₁` OR form, Lemma S | `survival_only.py cat11_OR --timeout=14400` | running |
| H1′ random pairs, k = 5 census | `h1_pairs.py sample results/pairs_k5_classes.txt 4 150 1 0 1` | **done**: 600/600 UNSAT, all certified |
| k = 7 hypotheses | `certify_census_hyp.py results/slack7_census.txt 7 {0..3} 4` | **done**: 452/452 classes, both certificates verified (`results/hyp_census7_final.json`) |
| H1′ pairs (all equal-depth pairs, ≤ 4 variables) | `h1_pairs.py run/cross` | **done**: 1,800 + 624 (depth 4) + 8 (depth 5), all UNSAT, all certified |
| `cat₁₁` Lemma S | `h1_survival.py cat11_AND` | timed out (2.3 h); open |
| `cat₁₅` `L_{≤5} ≤ 16`? | `cat_ld_point.py` | timed out (3 h); open |

## 10. Known limitations

* All computations are finite and small (≤ 16 variables); they cannot imply
  asymptotic statements.
* Results on > 4 variables rest on the SAT encodings (exactness-tested
  against simulators, validated on n ≤ 4) plus DRUP certificates where
  stated; for the `D ≤ 4` result every refutation and hypothesis is
  certified.
* Literature DB entries marked `BK` need bibliographic re-verification.

## 11. Next recommended actions

1. ~~Finish `D(g) ≤ 4`~~ **done** (H1 for every non-constant `g` with
   `D(g) ≤ 4`); ~~independent review of the chain~~ **done**
   (`agents/review_D4_chain.md`: no serious/moderate findings).
   Remaining: Lean formalisation of Lemmas 1′, S, K once Lean is permitted;
   a human expert review would be the next validation step.
2. A human proof of H1 for the strictly slack case. Lemma S settles every
   computed instance, but only by SAT. Look for further valid constraints
   (e.g. per-root-child survival bounds) that make `cat₁₁` and `D = 5` slack
   functions tractable.
3. `D₀ = 5` is out of reach by enumeration: Lemma K removes `k = 16`, but
   `k ≤ 15` essential variables remain. Structured families (caterpillars
   `cat₁₁–cat₁₅`, other AND-OR trees) are the realistic next targets.
4. **H2, exact KRW for outer XOR₂**: `D(g ⊕ g') = D(g) + 2`? Session 1 found
   defect 0 for all m ≤ 3 (solver). An analogue of Lemma S is valid: every
   restriction `y = b` yields `g` or `¬g`, so every `b` is an anchor. This
   is the natural next exact case, with m = 4 as the first new range.
5. Read arXiv:2611.36230, KRW 1995 and the AND-OR path literature (needs
   network access or another source).
6. Start A3 (formula size of compositions).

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
(verified intermediate result). Since session 2, every instance is
machine-checked independently of Lemma T: the 4 D = 5 instances now have
Lemma S + DRUP certificates. Lemma S is a short written proof that was
AI-reviewed; it has not been machine-formalised.
**Session 2:** **H1 for every non-constant `g` with `D(g) ≤ 4` (any number of
variables, both forms) — Level 2.**
* It rests on the written Lemmas 1′, S and K, census completeness, the CNF
  generators and the DRUP checker.
* It is independent of Lemma T/T′.
* Two independent AI reviews found no gap. It is not formalised and has had
  no human review.

It is not Level 3 or above: it is a finite special case of KRW, not a
resolution of anything.
