# Session 1 report (2026-12-01)

## Bottom line

* **P vs NP: unresolved. No candidate proof in either direction (Level 0).**
* Session output: a validated, adversarially reviewed computational
  laboratory for exact small-case complexity; reproduction of known results as
  validation; the start of an exact study of the KRW composition conjecture,
  including a precise finite sub-conjecture (H1), partial proofs, a negative
  result about proof techniques for H1, and machine-checked certificates.

## What was established (with evidence level)

| Result | Evidence | Novelty |
|---|---|---|
| Exact B₂ circuit sizes of all 222 NPN classes of 4-input functions; per-function distribution {0:10,1:60,2:456,3:2474,4:10624,5:24184,6:25008,7:2720} | SAT + independent exhaustive enumeration of all ≤ 7-gate circuits (agreement on every one of the 65,536 functions) | Known (Knuth); reproduction |
| `C_{U₂}(XOR_n) = 3(n−1)` for n ≤ 4 | SAT | Known (Schnorr); reproduction |
| Exact De Morgan depth of all 4-input NPN classes, histogram {0:1,1:1,2:7,3:59,4:151,5:2} | SAT + independent closure program | Likely known; reproduction |
| `D − ⌈log₂ L⌉ ∈ {0,1}` for all non-constant functions with n ≤ 4; exactly 34 NPN classes with slack 1 | Three independent closure programs | Not claimed novel |
| Lemma 1 (`L(f(g,h)) ≥ L(g)+L(h)` for disjoint g, h) and Lemma 1′ (H1 holds when `L_{≤D}(g) > 2^{D−1}`) | Written proofs, reviewed | Standard restriction arguments; not claimed novel |
| KRW defect δ = 0 for all 116 compositions with k, m ≤ 3 tested (all k=m=2; k=2,m=3; k=3,m=2); the last 5 needed 38–115 min each; no δ > 0 found | SAT (6-var instances; not DRUP-certified); Khrapchenko for the XOR₆ cases | Small-case data; we found no prior table (quick search; not a novelty claim) |
| **H1 (`D(g∧g') = D(g)+1`, AND and OR forms) for every g on ≤ 4 variables** (also for the 8-variable caterpillar) | Lemma 1 (187 classes); 64 plain DRUP certificates (D ≤ 4); Lemma T + closure tables (g1 OR); DRUP certificates of Lemma-T-constrained CNFs (g1 AND, g2 AND/OR, cat₈) | Literature status unknown (A2b §4); a finite statement, not a general theorem |
| **Lemma T** (tight case `L(g) = 2^{D−1}`): no AND-decomposition `g = u₁∧u₂` with `L_{≤D−1}(u₁)+L_{≤D−1}(u₂) ≤ L(g)` ⇒ H1 (AND); dually OR; plus structural necessary conditions (a)–(d) that turned > 1 h timeouts into ≈ 15 s DRUP-certified refutations | Written proof; independent adversarial review (correct; cosmetic fixes applied); cross-checked on 12 certified instances | Not claimed novel without a literature check; new to this project |
| Leaf-counting arguments (Lemma 1′) explain none of the 34 non-trivial H1 cases | Exhaustive computation of size-under-depth `L_{≤d}` | Negative result about a proof technique |

## What failed / was found wrong (kept on purpose)

* Four proof attempts for H1 (A2b §3): path/restriction structure (partial
  lemma only), saving the first KW bit (fails: partitions need not contain
  full rows), root case analysis (no contradiction), refined counting
  (provably insufficient for all n ≤ 4 cases).
* The adversarial reviewer found three serious/moderate issues (non-monotone
  circuit CNF used as if monotone in a certificate claim; H1 tested only in
  AND form; checker parser accepting malformed inputs). All fixed; see
  `agents/review_session1_responses.md`.
* Timeouts were not enforced inside single SAT calls (CaDiCaL has no
  interrupt in PySAT). Fixed with conflict budgets; no wrong answers resulted.
* The n=4 U₂ circuit table was stopped (too slow without symmetry breaking).

## Blockers

* Lean installation refused by the session permission policy.
* arxiv.org and Semantic Scholar unreachable (network policy); one possibly
  highly relevant paper (arXiv:2611.36230) could not be read.
* (Resolved during the session) GitHub push initially refused with 403;
  access was restored and all commits were pushed.

## Recommended next steps

1. Generalise Lemma T beyond the tight case, or find a counterexample to H1 among non-tight functions on 5–6 variables.
2. Read arXiv:2611.36230 and KRW 1995 to settle whether H1 is known.
3. Investigate the cross hard-core phenomenon (A2b): for which g does the
   glued-at-a-point partial function already force depth D(g)+1, and can that
   be proved in general?
4. Certify the KRW defect-0 results (DRUP), and extend the defect search to
   k or m = 4 (needs faster lower bounds, e.g. a symmetry-reduced KKN LP).
5. Exact formula *size* of compositions (A3).
