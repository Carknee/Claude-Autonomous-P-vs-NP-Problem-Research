# Responses to the session-1 adversarial review

Review: `agents/review_session1_adversarial.md` (independent agent, fresh
context, instructed to break the claims). Each finding was **reproduced by the
main session before acting** — agent reports are not taken on trust.

| # | Finding | Reproduced? | Action | Status |
|---|---|---|---|---|
| S1 | Circuit CNF ("exactly s gates, no dead gates") is not monotone in s; a single UNSAT certificate at s is not a lower bound | Yes: XOR₃/B₂ gives SAT pattern 0,1,0,1 for s = 1..4 | Added `certify.certify_circuit_lower_bound` (certifies every s < s₀); regression test; corrected `formal_verification/README.md`, A1, README. Reported sizes were already correct (upward scan) | Fixed |
| S2 | H1 test covered only `g ∧ g'` per NPN representative; `g ∨ g'` (= ¬(¬g ∧ ¬g')) is a different instance; "by duality" was circular | Yes (logic checked) | Added OR form to `and_of_copies.py` and `certify_lower_bounds.py`; OR sweep launched; docs corrected (68 = 34 × 2 instances) | Fixed (sweep running) |
| S3 | `drup_check` could print VERIFIED on satisfiable inputs via parser quirks (SATLIB `%`, split clauses, non-numeric tokens; overflow crash) | Yes: `p cnf 1 1 / 1 0 / % / 0` gave VERIFIED | Parser rewritten as strict token stream (integers only, range check, header/count check, unterminated-clause check); 6 attack cases added to `test_tools.py`. The RUP core was not at fault (reviewer: 5000 random cases vs. naive checker, 0 disagreements) | Fixed |
| m1 | Slack census count: 34 distinct classes (33 four-variable + 1 three-variable), not "1 + 34" / "35" | Yes | Corrected in A2, A2b, RESEARCH_STATE | Fixed |
| m2 | "P ⊄ NC¹ is weaker than P ≠ NP" is false (neither is known to imply the other) | Yes | Corrected in README and foundations | Fixed |
| m3 | `NC¹ ⊆ L` holds for uniform NC¹ only | Yes | Corrected in foundations | Fixed |
| m4 | README overstated "every result checked two independent ways" | Yes | Reworded precisely (independent cross-checks only for n ≤ 4 / ≤ 3) | Fixed |
| m5 | barriers.md asserted gate-elimination bounds are natural without source | Accepted | Removed the claim | Fixed |
| m6 | `trivial_size` convention (¬xᵢ costs 0) unstated | Yes | Stated in A1 | Fixed |
| m7 | brute-force pruning proof omitted why the label order is strict | Accepted | Added the distinct-functions argument to the header | Fixed |
| m8 | `depth_closure` header vs output (constants); contradictory `krw_small.py` docstring | Yes | Headers corrected | Fixed |
| m9 | Cached binaries in /tmp (`certify.py`, `and_of_copies.py`) could be stale/planted | Accepted | Both now always compile into a fresh private temp dir | Fixed |
| m10 | n=4 depth cross-check missing from tests | Accepted | Added to `test_tools.py` | Fixed |
| + | Reviewer expanded our n=4 B₂ class table to per-function counts and recalled matching Knuth counts | Our own expansion gives {0:10,1:60,2:456,3:2474,4:10624,5:24184,6:25008,7:2720} | Recorded in A1 as "matches counts recalled from memory; to be checked against TAOCP" (a recollection is not a citation) | Open (needs the book) |

Additional bug found by the main session in the same period (not by the
reviewer): PySAT's CaDiCaL backend does not implement `interrupt()`, so
time limits in `formula_sat.depth_at_most` were only enforced between CEGAR
iterations (no wrong answers; unbounded run time). Fixed with chunked
conflict budgets.

## Review of Lemma T (`agents/review_lemma_T.md`)

| Finding | Reproduced? | Action |
|---|---|---|
| Lemma T correct (AND and OR statements); script and closure correct; conditions (a)–(d) valid; four D=5 instances reproduced UNSAT with the reviewer's own encoding | — | Recorded in A2b; status raised to Level 2 for H1 (m ≤ 4) |
| "Twelve … D = 4" wrong: 10 with D = 4, 2 with D = 3 | Yes (`lemma_t_check.json`) | Corrected |
| Proof omits the "c₁ y-only" case and does not restate the simplification rules | Accepted | Added to the proof |
| Suggest noting that the OR-root step and (a)–(d) use only tightness | Accepted | Remark added |
