# RESEARCH_STATE

_Last updated: 2026-12-01, session 1 (in progress)._

## 0. One-paragraph summary

P vs NP remains **open**; this project has **no candidate resolution**
(Level 0 for the main question). Session 1 built a verified computational
laboratory (exact circuit size, exact formula depth/size, independent
brute-force cross-checkers, an independent DRUP proof checker), reproduced
known small-case results as validation, and started the KRW composition
experiments (direction A2).

## 1. Objectives

* Primary (long-term): a rigorous proof of P = NP or of P ≠ NP, pursued
  without bias toward either answer.
* Operational: produce verified intermediate results, honest negative
  results, and reusable verified tooling; never overstate.

## 2. Current research direction

* **A2 — KRW composition, exact small cases** (main active direction).
* **A1 — exact circuit complexity** (infrastructure + validation; active).
* See `ROADMAP.md` for all directions and priorities.

## 3. Most promising approaches (relative, not absolute)

Nothing in sight resolves P vs NP. Among *executable* directions, the most
promising for verifiable output are A2 (sharpening/falsifying finite forms of
the KRW conjecture) and A3 (formula-size composition), because they test
precise statements whose truth at small sizes is informative for proof
strategies.

## 4. Completed work

| Item | Where | Verification |
|---|---|---|
| Foundations and barriers notes | `mathematics/` | Reference material (established results) |
| Literature DB (with per-entry verification status) | `literature/LITERATURE_DB.md` | Partially web-verified |
| Exact circuit-size SAT tool (B₂, U₂) | `tools/circuit_sat.py` | Agrees with independent brute force on all n=3 classes and all n=4 B₂ classes (sizes ≤ 6) |
| Independent brute-force circuit enumerator | `tools/brute_circuits.cpp` | Soundness of prunings proved in header |
| Exact formula-depth SAT tool (CEGAR) | `tools/formula_sat.py` | Agrees with independent closure computation on all 221 non-constant 4-input NPN classes |
| Formula depth / size closure programs (n ≤ 4) | `tools/depth_closure.cpp`, `tools/size_closure.cpp` | Independent of SAT code |
| DRUP proof checker | `tools/drup_check/` | Positive and negative controls pass |
| n=4 B₂ exact table (222 NPN classes) | `experiments/circuit_size/results/npn_n4_B2.json` | Distribution {0:2,1:2,2:5,3:20,4:34,5:75,6:72,7:12}; matches published partial counts and Knuth's maximum 7 |
| KRW sweep, outer f on 2 vars, inner g on 2 vars | `experiments/krw_composition/results/krw_k2_m2.json` | All 8 compositions: defect 0 |

## 5. Active investigations

* KRW sweep k=2 (outer) × m=3 (inner): running (see §9).
* H1: `D(g ∧ g') = D(g) + 1` for disjoint copies — reduced (Lemma 1 in
  `approaches/A2_krw_composition.md`) to the 34 "depth-slack" NPN classes
  with m ≤ 4 (D(g) > ⌈log₂ L(g)⌉); test queued.
* n=4 U₂ exact table: running.
* Brute-force n=4 B₂ up to 7 gates (completes the independent cross-check): running.

## 6. Failed approaches / negative results

(none yet beyond environment blockers; the policy is to record every failure
here with the reason)

## 7. Important mathematical findings (this project)

* **Lemma 1 (easy, likely folklore):** for non-constant `g`, `h` on disjoint
  variable sets and any `f` depending on both inputs,
  `L(f(g, h)) ≥ L(g) + L(h)`; with `f = AND`, equality. Consequence:
  `D(g ∧ g') ≥ 1 + ⌈log₂ L(g)⌉`. Status: proved (short argument in A2 doc);
  novelty: **not claimed** (standard restriction argument).
* **Observation:** among the 221 non-constant 4-input NPN classes, exactly 34
  have `D(f) = ⌈log₂ L(f)⌉ + 1`, the rest have `D(f) = ⌈log₂ L(f)⌉`
  (computed with two independent closure programs; n = 3: one class, the
  function with truth table 00010110).

## 8. Unresolved questions

* Does H1 hold for all g? (Test running for m ≤ 4.)
* Is the defect `D(f)+D(g)−D(f∘g)` always ≤ 1? Where do defects come from?
* Formula-size analogue: when is `L(f∘g) < L(f)·L(g)`?

## 9. Current experiments

| Experiment | Command | Status |
|---|---|---|
| KRW k=2,m=3 | `experiments/krw_composition/krw_small.py 2 3 900 2` | running |
| n=4 U₂ table | `experiments/circuit_size/npn_table.py 4 U2 2` | running |
| Brute force n=4 B₂ ≤ 7 gates | `brute_circuits 4 7 B2` | running |

## 10. Known limitations

* All computations are finite and small (≤ 9 variables); they cannot imply
  asymptotic statements.
* Depth computations at depth ≥ 6 on ≥ 6 variables can time out; timeouts are
  reported as "unknown", never as results.
* Literature DB entries marked `BK` need bibliographic re-verification.

## 11. Next recommended actions

1. Finish k,m ≤ 3 KRW table; run H1 (AND and OR forms) on the 34 slack classes.
2. Certify every claimed lower bound (UNSAT) with DRUP and the checker.
3. Exact formula-size SAT tool → test `L(f∘g)` vs `L(f)L(g)`.
4. Adversarial review of encodings and claims by an independent agent.

## 12. Session-specific blockers

* **Lean 4 installation refused** by the session permission classifier
  (running a downloaded installer). Minimum intervention needed: allow
  installing elan/Lean (e.g. a permission rule for that command) or provide
  an environment with Lean preinstalled.
* arXiv API and Semantic Scholar API blocked by network policy.

## Completion levels (from the research brief)

Level 0 exploration · Level 1 preliminary · Level 2 verified intermediate ·
Level 3 candidate resolution · Level 4 mathematically established (awaiting
external review) · Level 5 independently validated. **Main question: Level 0.**
