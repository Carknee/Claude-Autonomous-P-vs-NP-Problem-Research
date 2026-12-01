# Responses to the focused review of DRUP checker v2

Review: `agents/review_drup_check_v2.md` (independent agent). Verdict: no
serious or moderate findings; no way found to obtain VERIFIED on a satisfiable
CNF or on a pair v1 rejects (21,528 differential checks vs a Python reference
checker, sanitizer / bounds-checked / all-hash-collide builds, 840 structured
checks, a 474k-line real proof).

| # | Finding | Action | Status |
|---|---|---|---|
| m1 | Header wording on unit deletions imprecise (deleting a reason clause is applied; only its implied literal stays) | Header reworded | Fixed |
| m2 | "propagation on D alone": the final conflict may use kept top-level literals | Header now states the argument with D plus the implied top-level literals T | Fixed |
| m3 | README reason for "v2 accepts ⇒ v1 accepts" incomplete | README now names both subset relations and the full-fixpoint property | Fixed |
| m4 | Memory never freed; deletion index ≈ 80 B/clause; speed-up workload-dependent | Documented in `formal_verification/README.md` | Documented |
| m5 | Deleting many identical copies is quadratic (hostile input only) | Documented here; not a soundness issue | Accepted |
| m6 | Weak 64-bit clause hash (collisions constructible) | Correctness unaffected (exact set comparison on collision; reviewer's all-collide build agreed on 3,206 cases); documented | Accepted |
| m7 | Unbounded variable indices (huge allocation; int overflow at 2³⁰−1), already in v1 | `MAXVAR = 2²⁴` cap → PARSE ERROR; attack test `huge_var` added | Fixed |
| m8 | Text after the refutation is not parsed; first header token not checked to be `p` | Header token now checked (attack test `bad_p_token`); trailing text after the empty clause is still not parsed (cannot affect soundness) | Partly fixed |
