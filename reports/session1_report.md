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
| Exact B₂ circuit sizes of all 222 NPN classes of 4-input functions; per-function distribution {0:10,1:60,2:456,3:2474,4:10624,5:24184,6:25008,7:2720} | SAT + independent brute force (sizes ≤ 6; ≤ 7 run pending), published partial table | Known (Knuth); reproduction |
| `C_{U₂}(XOR_n) = 3(n−1)` for n ≤ 4 | SAT | Known (Schnorr); reproduction |
| Exact De Morgan depth of all 4-input NPN classes, histogram {0:1,1:1,2:7,3:59,4:151,5:2} | SAT + independent closure program | Likely known; reproduction |
| `D − ⌈log₂ L⌉ ∈ {0,1}` for all non-constant functions with n ≤ 4; exactly 34 NPN classes with slack 1 | Three independent closure programs | Not claimed novel |
| Lemma 1 (`L(f(g,h)) ≥ L(g)+L(h)` for disjoint g, h) and Lemma 1′ (H1 holds when `L_{≤D}(g) > 2^{D−1}`) | Written proofs, reviewed | Standard restriction arguments; not claimed novel |
| KRW defect δ = 0 for all compositions with k, m ≤ 2 and (so far) k=2, m=3 and k=3, m=2, except cases left open by timeouts | SAT (6-var instances); Khrapchenko for XOR₂∘XOR₃ | Small-case data; we found no prior table (quick search; not a novelty claim) |
| H1 (`D(g∧g') = D(g)+1`) for every g on ≤ 4 variables in the AND form (32 of 34 slack classes certified by solver so far) and OR form (in progress) | SAT; DRUP certificates via `certify_lower_bounds.py` | See A2b §4 for literature status (unknown) |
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

1. Finish H1 OR-form sweep and certificates; caterpillar stress test (r ≤ 8).
2. Read arXiv:2611.36230 and KRW 1995 to settle whether H1 is known.
3. Investigate the cross hard-core phenomenon (A2b): for which g does the
   glued-at-a-point partial function already force depth D(g)+1, and can that
   be proved in general?
4. Exact formula *size* of compositions (A3).
