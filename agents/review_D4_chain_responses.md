# Responses to the review of the D ≤ 4 chain

Review: `agents/review_D4_chain.md`. An independent agent with fresh context
was asked to find a gap anywhere in "H1 for every g with D(g) ≤ 4" and in
Lemma K.

**Verdict: no serious or moderate findings; Lemma K is correct.** The
reviewer re-derived the k = 5 and k = 6 censuses and the 133 read-once
trees with its own code, and re-checked every results file:
* the k ≤ 4 coverage (32 classes, each certified in both forms);
* k = 5: all 726 records;
* k = 8: all 266 records;
* k = 6 and 7: via the merge verifier, with 0 problems;
* 8 spot re-runs, which all reproduce.

| # | Finding | Action | Status |
|---|---|---|---|
| m1 | "every Boolean function" must say "non-constant": with literal leaves, the constant `x ∧ ¬x` has depth 1 and so does its AND with a copy | "non-constant" added to the result statement, the A2b level line, RESEARCH_STATE, README and the report (the H1 statement at the top of A2b already had it) | Fixed |
| m2 | Stale "k = 7 open" text in A2b and RESEARCH_STATE | Both reworded as historical | Fixed |
| m3 | Lemma 1′ sits under "Proof attempts"; non-constancy, constant propagation and the OR form are implicit | Full restatement with these steps added to the A2b result section | Fixed |
| m4 | The one-line summary "machine-checked modulo Lemmas 1′ and S" omits census completeness and the CNF generators | Summary lines now list all dependencies (RESEARCH_STATE, README, report, A2b level line) | Fixed |
| m5 | `verify_census_results.py` covered only k = 6 and 7 | Wording corrected: k = 5 and k = 8 were checked by the reviewer's independent scripts | Fixed |
| m6 | `certificates_h1_M4.json` was reconstructed from the run log; hypothesis records do not store m | Accepted as documentation debt. The reviewer resolved both (JSON matches the log 64/64; re-runs match exactly) | Noted |
| m7 | Lemma K needs a citation for read-once uniqueness | Literature DB entry K11 added (Gurvich 1977; Karchmer–Linial–Newman–Saks–Wigderson 1993; Golumbic–Gurvich 2011), marked BK (from memory, not re-verified) and cited in Lemma K | Fixed (citation unverified) |

Not settled by the review: a positive control with (c) on at census scale
timed out. It shows nothing either way.
