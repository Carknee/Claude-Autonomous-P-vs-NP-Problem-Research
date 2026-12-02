# Responses to the k = 7 census review

Review: `agents/review_k7_census.md`. An independent agent with fresh
context was asked to break the claim that `results/slack7_census.txt` lists
every NPN class of 7-variable functions with `D = 4` and `L_{≤4} ≤ 8`.

**Verdict: no serious or moderate findings.** The reviewer's own exhaustive
checker (`indep7.c`, source in the review's appendix) shares no code with
the tool. It agrees on all 452 classes, all `L` values and all orbit sizes.
It also found exactly 64 excluded classes, each with a depth-3 formula.

| # | Finding | Action | Status |
|---|---|---|---|
| m1 | The k = 7 H1 records say "hypothesis certificates: certified separately", and `all_certificates_verified` covers only the survival certificate. No k = 7 hypotheses file exists yet | The `h1_census.py` docstring now states this explicitly. `certify_census_hyp.py results/slack7_census.txt 7` runs after the H1 check. Until `results/hyp_census7_final.json` exists, the docs call the k = 7 hypotheses uncertified (census plus solver assertions) | Open until the certification run |
| m2 | Stale `h1_census.py` docstring: it lists only the closure tools as sources | Docstring updated | Fixed |
| m3 | Stale k = 7 bullet in A2b ("Not done") | Bullet rewritten: census method, review outcome, H1 check running | Fixed |
| m4 | Dead code in `slack_census_patterns.cpp`; its line order differs from the closure tools' files | Dead code removed and output order documented. The rebuilt tool reproduces `slack7_census.txt` byte for byte, and the k = 5 and k = 6 censuses as sorted files | Fixed |
