# Responses to the session-2 adversarial review

Review: `agents/review_session2_adversarial.md` (independent agent, fresh
context, instructed to break Lemmas T′, R, S and the new encodings).
Verdict: no serious findings; Lemmas T′, R, S correct; no soundness bug in the
three CNF generators; the reviewer independently reproduced all 12 strictly
slack m ≤ 4 refutations and both cat₇ refutations with an encoding sharing no
code with ours (solver answers, not certified on its side).

| # | Finding | Reproduced? | Action | Status |
|---|---|---|---|---|
| M1 | Survival self-test much weaker than described: in 272/300 trials the minimum survivor count was 0, so "SAT at ℓ = min" (the direction that catches over-strong encodings) ran in only 28 trials; only the minimum over anchors was compared | Yes (logic of the old `selftest` is as described) | `selftest` rewritten: per-node, per-anchor comparison of CF/SV with a syntactic simulator (16,170 node checks), plus cardinality checks on rejection-sampled trees with min ≥ 1 (200 checks); 0 mismatches. Document text corrected | Fixed |
| m1 | "900 boundary checks" not reproducible from the repository | Yes (the run used a scratchpad script) | Script added as `tools/validation/validate_sizedepth.py` with the recorded log | Fixed |
| m2 | Latent ID collision in `h1_structured.structured_cnf` (and session-1 `h1_depth5_structured.py`): cardinality auxiliaries not reserved; reachable only if an anchor point were missing from the point set | Accepted (current call paths always include anchors; reviewer: 0 collisions there) | `pool.occupy` + `pool.top` update after the encoder; assertion that all anchor points are in the point set; cat₇/cat₈ structured runs re-done after the fix (same verdicts, all certificates verified) | Fixed |
| m3 | Verdict string printed even if a certificate reports `verified: false` | Yes | `do_case` (both scripts) now records `all_certificates_verified` and replaces the verdict by "certificate FAILED -- no claim" otherwise. All existing records had all flags true | Fixed |
| m4 | Stale sentence: "cat₇ … AND form remains undecided" | Yes | Updated | Fixed |
| m5 | `L_{≤4}(cat₇) = 8` documented only as `≥ 8`; no 8-leaf formula recorded | Yes | Reviewer's 8-leaf depth-4 formula recorded (checked on all 128 inputs by us); reviewer's closure check of `D(cat₇) ≥ 4` cited | Fixed |
| m6 | Lemma R: `C^∨_1`, `C^∧_1` undefined; "≥ r leaves" step implicit | Yes | Definitions and the clause added | Fixed |
| m7 | "Control" claim had no code or recorded output; valid only without (c) | Yes | `h1_survival.py control` added (survival-only CNF, `use_c=False`, depth D+1, the 12 strictly slack instances), output to `results/h1_survival_control.json`; document states that (c) must be off. Run completed: 12/12 SAT with verified formulas | Fixed |
| m8 | Lemma T′ still labelled "not yet independently reviewed" | Accepted | Label updated (AI review; no human expert review) | Fixed |
