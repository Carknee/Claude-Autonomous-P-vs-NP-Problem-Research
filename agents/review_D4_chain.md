# Adversarial review: the `D(g) ≤ 4` chain for H1 (and Lemma K)

Date: 2026-12-02. Independent reviewer agent (AI). An AI review does not replace review by a human expert.

**Claim under review.** `approaches/A2b_H1_and_of_two_copies.md`, "Result (session 2)":

> H1 holds in both forms for every Boolean function `g` with `D(g) ≤ 4`, with any number of variables.

That is, `D(g ∧ g') = D(g ∨ g') = D(g) + 1`. The chain behind it:
- the NPN / inessential-variable reduction;
- Lemma 1′ and the finiteness Observation;
- the per-`k` evidence (k ≤ 4 from session 1; k = 5, 6, 7 censuses with Lemma S refutations; k = 8 read-once);
- added during this review (commit `77eed93`): **Lemma K**, which now gives k = 8 by hand.

**Not redone in depth** (reviewed elsewhere):
- Lemmas T′, R, S and their encoders: `review_session2_adversarial.md`;
- the DRUP checker: `review_drup_check_v2.md`;
- the k = 7 census list: `review_k7_census.md`.

I read the Lemma S encoder again only as far as the glue depends on it.

**Ground rules followed.**
- This file is the only repository file I created. I modified no file, committed nothing, and did not touch the running jobs. `git status` was clean after every run.
- All computation was single-threaded, about 11–12 CPU-minutes in total (itemised in §7).
- Scratch files are in `/tmp/claude-0/-home-user-Claude-Autonomous-P-vs-NP-Problem-Research/a90cbd0c-7bd0-56b2-b7c2-3ae85779010c/scratchpad/d4/`. The source of my independent census checker is in the appendix.

## Summary verdict

**I found no gap in the chain.** The reduction, Lemma 1′ and the case split are correct, and the case split leaves no hole for any `D ∈ {0,…,4}` or any `k ∈ {1,…,8}`.

**Independently re-derived.** With my own code, which shares nothing with the repository tools:
- **k = 5 census:** 363 classes. Canonical forms, `L_{≤4}` values and orbit sizes are identical.
- **k = 6 census:** 716 classes, also identical. The side counts match the documented ones: 8,712,476 depth-≤3 functions and 34,193,408 full-support functions in the classes.
- **k ≤ 4 coverage:** exactly 32 NPN classes on ≤ 4 variables have `D ≤ 4` and `L_{≤D} ≤ 2^{D−1}`. Each has a VERIFIED session-1 plain-encoding certificate in **both** forms, at depth exactly `D(g)`, for the **same** representative.

**k = 8, two independent routes.**
- My own tree enumeration and Kraft computation give exactly the 133 trees in the result files. Every truth table matches its tree and has 8 essential variables. All 266 Lemma S certificates and the 133 `D ≥ 4` certificates are recorded as verified.
- Lemma K's proof is correct (§5).

**Result files.** `verify_census_results.py` gives 0 problems for k = 6 and k = 7. My own checks give 0 problems for k = 5 and k = 8. Spot re-runs of 8 instances across all categories reproduce: UNSAT, every certificate VERIFIED.

**Findings.**
- **Serious: none.**
- **Moderate: none.**
- **Minor: 7.** They concern wording, stale text, presentation and provenance. None changes the conclusion.

## Findings

| # | Severity | Finding | Evidence |
|---|---|---|---|
| m1 | minor | **The statement omits "non-constant".** The headline says "every Boolean function `g` with `D(g) ≤ 4`". In this model (no constant leaves), `0 = x ∧ ¬x` has `D = 1`, and `D(0 ∧ 0') = 1 ≠ 2`, so the literal statement fails for constant `g`. The H1 definition at the top of A2b says "non-constant", and every proof uses it: Lemmas 1′ and S need an anchor `y* ∈ S ≠ ∅`. Add "non-constant" | A2b "Result (session 2)" (≈ line 529); `RESEARCH_STATE.md` lines 26–27; `README.md` line 47; `reports/session2_report.md` line 37 |
| m2 | minor | **Stale text contradicts the headline.** A2b's "*Extended later in session 2*" paragraph still says "The case of exactly 7 essential variables is **open**". Only the theorem-level summary line above it is marked "superseded". `RESEARCH_STATE.md` §5 still says "H1 for every `g` with `D(g) ≤ 4` is now open only for `g` with exactly 7 essential variables" | A2b lines 595–596; `RESEARCH_STATE.md` line 102 |
| m3 | minor | **Lemma 1′ is badly placed and its proof is terse.** It carries the whole reduction, yet it is stated inside "Attempt 4" of §3, whose heading says "Proof attempts (all incomplete — preserved deliberately)". Its two-sentence proof leaves three things implicit: (i) `g` non-constant, so an anchor exists; (ii) constant propagation after the restriction; (iii) the OR form, via `¬g` and `L_{≤D}(¬g) = L_{≤D}(g)`. I reconstructed the proof and it is correct (§2). Suggest a standalone statement next to Lemma S | A2b lines 105–111 |
| m4 | minor | **The one-line trust summary is narrower than the real trust base.** "Machine-checked modulo the written Lemmas 1′ and S" leaves out two things. First, census completeness: an exhaustive but uncertified computation. Second, correctness of the CNF generators: DRUP proves the CNF is UNSAT, not that the CNF encodes the intended statement. The detailed "*What it rests on*" list in A2b does name both, so only the summary sentence is too narrow | A2b lines 11–13; `RESEARCH_STATE.md` lines 28–30; `reports/session2_report.md` line 37 |
| m5 | minor | **"All shard outputs … re-checked by `verify_census_results.py`" holds only for k = 6, 7.** The k = 5 records predate the `all_certificates_verified` guard: the field is absent in all 726, so the script would flag every one. k = 8 has no checker script. My own checks (§4.3) find all certificates in both files present and VERIFIED, so correctness is unaffected | `h1_census5_final.json`; `check_k5_k8.py` output |
| m6 | minor | **Provenance gaps.** `certificates_h1_M4.json` is "reconstructed from the run log", and no CNF/proof pairs are archived. The `hyp_census*_final.json` records do not store `m`. My checks close both: (a) the JSON equals the log, 64/64 records field by field; (b) re-running 2 of the 64 instances reproduces the logged point counts, clause counts and proof lengths exactly (31 / 11,210 / 61,900 and 30 / 10,882 / 67,909); (c) re-certifying 5 hypotheses with the documented `m` (3 at k = 7, 2 at k = 6) reproduces the stored checker lines exactly, including lemma and deletion counts, which pins down `m` | §4.5 |
| m7 | minor | **Lemma K cites a classical theorem without a reference.** It rests on the uniqueness of read-once formulas, which is classical (Kuznetsov; Gurvich; Karchmer–Linial–Newman–Saks–Wigderson). Lemma R proves only the caterpillar special case. Add a citation. A side note, not a flaw: Lemma K also settles the two `D = 3`, k = 4 slack classes by hand | A2b, Lemma K |

## 1. The reduction (NPN, inessential variables)

**NPN invariance.** Let `h(x) = g(π(x) ⊕ a) ⊕ o`, and write `T` for the input transform.
- If `o = 0`: `h ∧ h' = (g ∧ g') ∘ (T × T)`. This is a renaming of literals on each side, so depth is preserved.
- If `o = 1`: `h ∧ h' = ¬g∘T ∧ ¬g'∘T = ¬(g ∨ g') ∘ (T × T)`. De Morgan gives `D(¬F) = D(F)`: push negations to the leaves, and no constants are needed.
- Also `D(h) = D(g)`.

So H1-AND for every member of a class is equivalent to H1-AND and H1-OR for one representative, provided both forms are run on the same representative. If one ran AND on `g` and OR on `¬g`, that would be one instance twice and would leave `g ∨ g'` uncovered. **Checked:** every AND/OR pair uses the same representative in all five evidence files:
- `certificates_h1_M4.json`: 32 representatives;
- k = 5, 6, 7 files: 363, 716 and 452 representatives, compared on `g_tt`;
- `h1_readonce8_lemmaS_final.json`: 133 trees.

**Inessential variables.** Take non-constant `f` with an inessential `z`. Substitute a constant for `z` and propagate. This gives a constant-free formula for the same function, with no more leaves and no greater depth. So `D` and `L_{≤d}` are unchanged, both for `g` and for `G` (whose inessential variables are exactly the copies). The reverse direction (adding variables) is trivial.

**Conclusion.** One representative per NPN class, on its essential variables, in both forms, is enough, for non-constant `g` (see m1).

## 2. Lemma 1′, the Observation and the case split

**Definition of `L_{≤d}`.** It is the least number of leaves of a De Morgan formula of depth ≤ d. It is used consistently in five places:
- Lemma 1′ and Lemma S;
- the census tools: `best3` is an exact depth-layered DP of min leaves, and `L4 = min best3(a) + best3(b)` over `f = a op b`, with `f` not of depth ≤ 3;
- the SAT encoder `formula_sizedepth_sat.sizedepth_cnf`: positions in the complete depth-`d` tree, "**at most** `s` leaves" by cardinality, so UNSAT at `s = ℓ − 1` gives `L_{≤d} ≥ ℓ`;
- my own closure.

For a `D = 4` function, every depth-≤4 formula has a gate root, so `A op B` with `A`, `B` of depth ≤ 3 is the complete form.

**Lemma 1′.** Let `D = D(g)`, `g` non-constant, and suppose `φ` has depth ≤ D and computes `G = g(x) ∧ g(y)`.
1. For `y* ∈ g⁻¹(1)`, substitution and constant propagation give a formula for `g`. It has depth ≤ D and its leaves are among the x-leaves. So `#x ≥ L_{≤D}(g)`, and likewise `#y ≥ L_{≤D}(g)`.
2. A depth-`D` formula has at most `2^D` leaves.
3. So `L_{≤D}(g) ≤ 2^{D−1}`. Contrapositively, `L_{≤D}(g) > 2^{D−1}` gives `D(G) ≥ D + 1`, and `D(G) ≤ D + 1` is trivial.
4. The OR form follows by applying this to `¬g`.

Correct (presentation: m3).

**Observation.** If `L_{≤D}(g) ≤ 2^{D−1}`, then `g` has a formula with ≤ `2^{D−1}` leaves, hence ≤ `2^{D−1}` essential variables. Correct.

**Case split.** It covers every depth and every number of essential variables:

| D | slack condition `L_{≤D} ≤ 2^{D−1}` | covered by |
|---|---|---|
| 0 | `1 ≤ 1/2`: impossible | Lemma 1′ |
| 1 | `L_{≤1} ≥ 2 > 1` (one leaf means depth 0) | Lemma 1′ |
| 2 | `L_{≤2} ≥ 3 > 2` (two leaves give depth ≤ 1) | Lemma 1′ |
| 3 | `L_{≤3} ≥ 4` (three leaves give depth ≤ 2), so slack forces `L_{≤3} = 4`, hence k ≤ 4 | k ≤ 4 evidence; also Lemma K for k = 4 |
| 4 | `5 ≤ L_{≤4} ≤ 8`, hence k ≤ 8 | k ≤ 4: session 1; k = 5, 6, 7: censuses; k = 8: read-once / Lemma K |
| 3 or 4, any k with `L_{≤D} > 2^{D−1}`; in particular any k > 2^{D−1} | — | Lemma 1′ |

**My closure confirms the small-depth rows.** No class with `D ≤ 2` is slack, and the slack `D = 3` classes have `L = 4` and k = 4. A depth-≤3 formula has ≤ 8 leaves (true, used correctly).

**k = 8 equals read-once depth 4.**
- *Inclusion.* A `D = 4`, `L_{≤4} ≤ 8` function with 8 essential variables has a formula with exactly 8 leaves, one per variable. So it is read-once with `rd ≤ 4`, and `rd ≥ D = 4`.
- *Converse.* If such a function had `D ≤ 3`, its depth-3 formula would have ≤ 8 leaves and hence be read-once, giving `rd ≤ 3`.

So the k = 8 slack functions are exactly the read-once functions with `rd = 4`. Correct.

**Two notes on the k ≤ 4 certificates.**
- **They need no hypothesis certificate.** The certified depth `d` comes from `min_depth`, which returns a formula verified on all inputs, so `D(g) ≤ d`. UNSAT then gives `D(G) > d ≥ D(g)`, and with `D(G) ≤ D(g) + 1` this forces `D(G) = D(g) + 1` (and `d = D(g)`).
- **Census lines need no certified upper bound either.** For census lines, `D(g) ≤ 4` rests on a formula that `do_case` checks by evaluation, not on a certificate. That is harmless. A wrongly included line could only be a function outside the claim's scope. Completeness is what matters, and §4.1 checks it independently.

## 3. Per-instance logic in the code paths

| Path | Formula depth `d` | `ℓ` | `D(g) ≥ 4` (needed for (c)) | `ℓ ≤ L_{≤4}(g)` (needed for (s)) | Anchors |
|---|---|---|---|---|---|
| k = 5: `h1_census5.py` → `HS.do_case` | 4 (hard-coded in `CASES`) | census `L` | inline DRUP certificate (`depth_cnf(g,m,3,pts)`) | inline DRUP certificate (`sizedepth_cnf(g,m,4,ℓ−1,pts)`); the claim string checked equal to `L` for all 726 | all of `S` (`anchor_limit` null in all records) |
| k = 6, 7: `h1_census.py --no-hyp-cert` → `do_case` | 4 | census `L` | `certify_census_hyp.py` (same CNFs), matched by `verify_census_results.py` (`ell == L`) | same | all |
| k = 8: `certify_readonce8_lemmaS.py` → `HS.run(g, 8, 4, 8, form)` | 4 | 8 | `h1_readonce8.py` DRUP certificate | trivial (8 essential variables) | all |
| k ≤ 4: `certify_lower_bounds.certify` | `D(g)` (`min_depth`) | — (plain encoding, no Lemma S) | not needed (§2) | not needed | — |

**What I re-checked in the encoder, as it concerns the glue.**
- `survival_cnf` reuses the base encoder's variables `A(v)`, `Y(v,t)` and `L(u,l)` through identical pool keys.
- The anchor point for side x is `t = a << m`, which is `y = a`, `x = 0`. The x-variables are the low bits, as in `boolfn.compose`.
- `S = g⁻¹(1)` for AND and `g⁻¹(0)` for OR.
- Anchor points are always put in the point set (`run`), so the `AB`/`KL` definitions are exact.
- The (c) units `H_x(2)`, `H_y(2)`, `H_x(3)`, `H_y(3)` are valid because the formula depth equals the certified lower bound 4.
- `lex_sb=True` (the default in `survival_cnf`) is compatible with (c) and (s). The condition at node `v` depends only on the two child functions. Child swaps preserve the root-children test and every anchor's survivor count. So every formula for `G` has an orientation that satisfies all constraints simultaneously.
- **Soundness of the point set.** UNSAT on any point set and any anchor subset is sound, since a real formula satisfies every constraint.

## 4. Independent checks I ran

### 4.1 Census re-derivation for k = 5 and k = 6 (my `indep.c`, appendix)

**How the checker differs from the census tools.**

| Step | My checker | Census tools |
|---|---|---|
| Overall method | `f = A op B` with `A` restricted to **normalised** formulas with ≤ 4 leaves | All pairs of layer lists |
| Normalised formulas for `A` | Variables in first-occurrence order, first occurrences positive, later polarities free | — |
| Other side `B` | Any depth-≤3 function with `L3(B) ≤ 8 − |A|` | — |
| Orbit enumeration | Heap's algorithm with bit-level variable swaps, plus Gray-code negations | Per-bit transform over all group elements |
| Data structures | My own hash table and depth-≤3 closure | Their own |

**Why normalising `A` loses nothing.** Take a leaf-minimal decomposition `f = A op B` with `L3(A) ≤ L3(B)`, so `L3(A) ≤ 4`. Apply the input NP transform that normalises `A`'s minimal formula. This maps the decomposition to a candidate with the same counts. Hence:
- every class with full support, `D = 4` and `L_{≤4} ≤ 8` has a candidate member;
- the class minimum over candidates equals `L_{≤4}`.

This is the same `minL` argument that `review_k7_census.md` verified.

**Results.**

| | k = 5 | k = 6 |
|---|---|---|
| depth-≤3 functions | 695,496 | **8,712,476** (A2b: 8,712,476) |
| combinations tried | 3,524,160 | 19,230,272 |
| full-support `D = 4` candidates | 85,208 | 979,056 |
| NPN classes | **363** | **716** |
| functions in these classes | 1,741,568 (= census orbit sum) | **34,193,408** (A2b: 34,193,408) |
| vs `slack5_census.txt` / `slack6_census.txt` | **identical after sorting** (tt, `L`, orbit) | **identical after sorting** |
| run time | 0.8 s | 11 s |

The internal sanity checks passed:
- each orbit enumeration produced exactly |G| elements;
- no orbit met the depth-≤3 set.

The `L` distributions also agree:
- k = 5: 43 classes at L = 7 and 320 at L = 8; my code also finds no class at L ≤ 6;
- k = 6: 6 / 54 / 656 at L = 6 / 7 / 8.

### 4.2 k ≤ 4 coverage (`indep.c 4 closure4` + `check_m4.py`)

**The closure.** An exact layered closure over all 65,536 4-input functions. It found 8 + 50 + 684 + 17,064 + 47,634 functions at depths 0–4 and 96 at depth 5; constants have depth 1.

**What it shows.**
- The `D`-slack classes with `D ≤ 4` number **32**, by (`D`, `L_{≤D}`, `m`):
  - (3, 4, 4): 2 classes;
  - (4, 7, 4): 6 classes;
  - (4, 8, 3): 1 class (EXACT-1₃);
  - (4, 8, 4): 23 classes.
- **Every one** has VERIFIED plain-encoding certificates in both forms, at `d = D`, with `n = 2m` and the right support.
- No certificate belongs to a non-`D`-slack class.
- The `Dg` values in both `and_of_copies_M4*.json` files (221 classes each) match my closure.
- There are 221 non-constant classes in total.

### 4.3 Result files for k = 5 and k = 8 (`check_k5_k8.py`, my own code)

**k = 5.**
- 363 census lines, each with full support and `L ∈ [5, 8]`.
- 726 records, exactly one per class and form, none extra.
- In every record: `m = 5`, `D = 4`, `ell = L`, `anchor_limit` null, verdict UNSAT.
- In every record, all three certificates are present with `verified: true` and a checker line starting "VERIFIED": the `D` lower bound, `ℓ` (claim string equal to `L_{≤4}(g) ≥ L`), and survival.
- 86 instances are strictly slack (A2b: 86).
- Survival solve time: mean 7.8 s, maximum 155.4 s (A2b: 7.8 s and 155 s).

**k = 8.**
- **My own enumeration.** I built series-reduced trees as canonical strings, a different representation from `h1_readonce8.py`. The counts for n = 1..8 are 1, 1, 2, 5, 12, 33, 90, 261 (A000669). By Kraft depth the 261 split as 3:20, 4:**133**, 5:84, 6:22, 7:2.
- **Tree set.** The 133 records are pairwise distinct and form exactly my depth-4 set.
- **Per record:**
  - the truth table recomputed from the tree equals `g_tt_hex`;
  - all 8 variables are essential;
  - the `D ≥ 4` certificate is VERIFIED;
  - the structured certificates are VERIFIED.
- **Lemma S records.** There are 266, matching trees × forms, each UNSAT with a VERIFIED certificate. Mean 112.4 s, maximum 287.0 s (A2b: 112 s and 287 s).
- **0 problems.**

### 4.4 `verify_census_results.py` for k = 6 and k = 7 (output to scratch, not `results/`)

| Input | Result |
|---|---|
| k = 6, from the shard files + `hyp_slack6_census_shard{0,1}.json` | 716 classes, 1432/1432 found, **0 problems**, hypotheses all verified |
| k = 7, from the shard files + `hyp_slack7_census_shard{0..3}.json` | 452 classes, 904/904 found, **0 problems**, hypotheses all verified |
| k = 6, from `h1_census6_final.json` + `hyp_census6_final.json` | 0 problems |
| k = 7, from `h1_census7_final.json` + `hyp_census7_final.json` | 0 problems |

**Comparison with the committed files.**
- k = 7: my merged file is byte-identical to `h1_census7_final.json`.
- k = 6: the 1,432 records are identical, but in a different order (the census file order differs from the committed file's sort order).

**The documented statistics match `survival_seconds`:**
- k = 6: 120 strictly slack instances, mean 11.3 s, maximum 549 s;
- k = 7: the doc's "mean 84 s, maximum 25 min" is the total `seconds`, including certification.

### 4.5 End-to-end spot re-runs (repository code, read-only import; temp files in scratch)

These runs test reproducibility, not independence: they use the same code.

**Session 1, plain encoding.** EXACT-1₃ (`00010110`), AND and OR at `d = 4`. Both VERIFIED, with exactly the logged points, clauses and proof lines.

**Full `do_case` runs, including fresh hypothesis certificates.** Every one was UNSAT with all three certificates VERIFIED:

| Instance | k | `ℓ` |
|---|---|---|
| `c5_001bff00_OR` | 5 | 8 |
| `c5_0001aaaa_OR` | 5 | 7 |
| `c6_fffffff1111_OR` | 6 | 8 |
| `c6_1aaaaaaaf_OR` | 6 | 7 |
| `c7_ffff03ff015503ffffff_AND` | 7 | 8 |

**k = 8.** Lemma S, `ℓ = 8`, on tree `('L','L','L',('L','L','L','L','L'))`, AND form: UNSAT, certificate VERIFIED.

**Hypothesis re-certification.** I re-certified 3 k = 7 and 2 k = 6 hypotheses (`D ≥ 4` and `L_{≤4} ≥ ℓ`). All were VERIFIED, and the checker lines were identical to the stored records (see m6).

### 4.6 Attempted, inconclusive: a positive control with (c) on

**The idea.** If `g = A op B` is a leaf-minimal depth-4 formula, then `(A(x) op A(y)) op (B(x) op B(y))` is a depth-5 formula for `G`. It satisfies (c) and has `≥ L` survivors at every anchor. So at depth 5, for the matching form, the survival CNF with (c) and `ℓ = L` must be SAT.

**What happened.** I ran it on `0001aaaa` (k = 5, L = 7; both forms) and `001bff00` (AND form):
- all three runs timed out at 150 s without an answer;
- I stopped the rest to stay within the CPU budget.

This is neither evidence for nor against the encoder. The repository's own control (`results/h1_survival_control.json`, without (c), m = 4) needed 85–455 s per SAT instance. The (c) units are four trivially correct clauses on exact `H` definitions.

## 5. Lemma K (commit `77eed93`)

**Statement.** Let `g` have `k` essential variables and `D = D(g) ≥ 1`. If `k ≥ 2^{D−1}`, H1 holds in both forms.

**Case k > 2^{D−1}.** `L_{≤D} ≥ k`, so Lemma 1′ applies. Correct.

**Case k = 2^{D−1}, step by step.**
1. **`g` is read-once with `rd(g) = D`.** If `L_{≤D} > 2^{D−1}`, Lemma 1′ applies. Otherwise `L_{≤D}(g) = k`, because every formula reads every essential variable. A `k`-leaf formula reads each essential variable exactly once and no other variable. So `g` is read-once with `rd(g) ≤ D`, and `rd(g) ≥ D(g) = D`.
   - Non-constancy is needed for `k ≥ 1`. `D ≥ 1` with `g` non-constant forces `k ≥ 2`, so the root of `g`'s alternating tree is a gate, as the proof assumes.
2. **The Kraft rule.** By uniqueness, the read-once formulas of `g` are exactly the binary refinements of its alternating tree. Children can independently take their own optimal refinements, so the optimal depth of a node is `min{d : Σ 2^{dᵢ} ≤ 2^d}`.
   - I checked this rule against exhaustive pairwise merging, which covers every binary arrangement, for all multisets of 2–6 child depths in 0..4: **0 mismatches**.
3. **The condition at `g`'s root.** `rd(g) = D` means the root children satisfy `Σ 2^{dᵢ} > 2^{D−1}`, by minimality. Correct.
4. **The merge at `G`'s root.** `G = g ∧ g'` is read-once on `2k = 2^D` essential variables (both copies are essential since `g` is non-constant).
   - If `g` has an AND root, the alternating tree of `G` has an AND root whose children are the root children of both copies. Merging keeps the tree alternating, because those children are OR-nodes or leaves. So `Σ = 2·Σ_g > 2^D`.
   - If `g` has an OR root, `G`'s AND root has the two children `g` and `g'`, each of depth `D`. So `Σ = 2^{D+1} > 2^D`.
   - Either way `rd(G) ≥ D + 1`. Correct.
5. **The contradiction.** A depth-`D` formula for `G` has ≤ `2^D` leaves on `2^D` essential variables. So it is read-once of depth `D`, contradicting `rd(G) ≥ D + 1`. This uses uniqueness for `G` as well. Correct.
6. **The OR form.** Apply the AND case to `¬g`, which has the same `k` and `D` and the dual tree. Alternatively, swap the roles of AND and OR in step 4. Correct.

**The 133 trees, recomputed with my own code.**
- `rd(g) = 4` for all of them.
- AND form: the root children of both copies, merged, give `rd(G) = 5` for all 133.
- OR form: `G`'s OR root has the children `g` and `g'`, giving `rd(G) = 5` for all 133.

This agrees with the commit message.

**Verdict on Lemma K: correct.** It does settle k = 8 for `D = 4` by hand, given the classical uniqueness theorem (citation: m7). As a side effect it also settles the two `D = 3`, k = 4 slack classes. The remark "the range `k ≤ 2^{D₀−1}` shrinks to `k < 2^{D₀−1}`" is right: for `D(g) < D₀` the bound `k < 2^{D(g)−1}` is smaller still.

## 6. What I did not check

- **The k = 7 census:** not re-derived. My checker is 64-bit, so N ≤ 6. I rely on `review_k7_census.md`, which re-derived it exhaustively.
- **The DRUP checker and the encoder self-tests:** not re-reviewed. I did not recheck individual certificates from scratch; no CNF/proof pairs are archived. My spot re-runs regenerate and re-verify 10 CNFs.
- **Survival records:** I did not re-derive which point sets were used. They are irrelevant to soundness: UNSAT on any point subset is sound.
- **The positive control with (c) at census scale:** inconclusive (§4.6).

## 7. What I ran (CPU, single-threaded)

| Run | CPU time |
|---|---|
| `indep 4 closure4` | 1.3 s |
| `indep 5 census` | 0.8 s |
| `indep 6 census` | 11 s |
| `check_m4.py` | 1.3 s |
| `check_k5_k8.py` | < 1 s |
| `verify_census_results.py`, ×4 | a few s |
| `spot.py` | 131 s |
| `hypcheck.py` | ≈ 40 s |
| Kraft checks | < 1 s |
| `posctl.py` | ≈ 7.5 min, stopped |

Total: about 11–12 CPU-minutes. All scripts are in the scratch directory named above.

## Appendix: `indep.c` (reviewer's independent closure and census checker)

Build and run:

```
gcc -O2 -o indep indep.c
./indep 4 closure4 > closure4.txt
./indep 5 census > c5.txt
./indep 6 census > c6.txt
```

Then compare with `sort` against the census files.

<details><summary>source</summary>

```c
// indep.c -- reviewer's independent closure / census code (shares no code with
// tools/slack5_census.cpp, tools/slack_census64.cpp, slack_census_patterns.cpp).
//
// Modes:
//   indep N closure4      (N = 4): for every 4-input function print
//                          "tt D Lle_D" for D <= 4 (D = 5 printed as "tt 5 -1")
//   indep N census        (N = 5 or 6): NPN classes of full-support N-input
//                          functions with D = 4 and L_{<=4} <= 8, by
//                          "f = A op B, A from a NORMALISED <=4-leaf formula,
//                          B any depth-<=3 function with L3(B) <= 8 - |A|"
//                          (every class has such a member; see report).
// Truth tables: bit t = f(x), x_i = (t >> i) & 1.
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef uint64_t u64;
static int N, P;
static u64 FULL, VAR[6];

// ---------------- hash map u64 -> uint8 ----------------
typedef struct { u64* k; uint8_t* v; uint8_t* used; size_t cap, n; } HM;
static void hm_init(HM* h, size_t cap) { h->cap = cap; h->n = 0; h->k = malloc(cap * 8); h->v = malloc(cap); h->used = calloc(cap, 1); if (!h->k || !h->v || !h->used) { fprintf(stderr, "oom\n"); exit(2); } }
static inline size_t hidx(u64 x, size_t cap) { x ^= x >> 33; x *= 0xff51afd7ed558ccdULL; x ^= x >> 33; x *= 0xc4ceb9fe1a85ec53ULL; x ^= x >> 33; return (size_t)x & (cap - 1); }
static inline long hm_find(const HM* h, u64 x) { size_t i = hidx(x, h->cap); while (h->used[i]) { if (h->k[i] == x) return (long)i; i = (i + 1) & (h->cap - 1); } return -1; }
static inline void hm_min(HM* h, u64 x, int v) {   // insert or lower value
    size_t i = hidx(x, h->cap);
    while (h->used[i]) { if (h->k[i] == x) { if (v < h->v[i]) h->v[i] = (uint8_t)v; return; } i = (i + 1) & (h->cap - 1); }
    h->used[i] = 1; h->k[i] = x; h->v[i] = (uint8_t)v; h->n++;
    if (h->n * 10 > h->cap * 7) { fprintf(stderr, "hash too full\n"); exit(3); }
}

// ---------------- bit operations ----------------
static inline u64 negv(u64 f, int i) { int s = 1 << i; return (((f & VAR[i]) >> s) | ((f << s) & VAR[i])) & FULL; }
static inline u64 swapv(u64 f, int p, int q) {
    if (p == q) return f;
    if (p > q) { int t = p; p = q; q = t; }
    int delta = (1 << q) - (1 << p);
    u64 M = VAR[p] & ~VAR[q] & FULL;
    return (f & ~(M | (M << delta)) & FULL) | ((f & M) << delta) | ((f >> delta) & M);
}
static inline int essential(u64 f, int i) { return negv(f, i) != f; }
static int fullsupport(u64 f) { for (int i = 0; i < N; i++) if (!essential(f, i)) return 0; return 1; }

// ---------------- depth closure with min leaves ----------------
typedef struct { u64* f; uint8_t* L; long n; } List;
static List list_of(const HM* h) {
    List l; l.n = 0; l.f = malloc(h->n * 8 + 8); l.L = malloc(h->n + 1);
    for (size_t i = 0; i < h->cap; i++) if (h->used[i]) { l.f[l.n] = h->k[i]; l.L[l.n] = h->v[i]; l.n++; }
    return l;
}
// next level: start from all entries of prev (L_{<=d} <= L_{<=d-1}), add OP(a,b)
static void next_level(HM* out, const List* prev, int maxL) {
    for (long i = 0; i < prev->n; i++) hm_min(out, prev->f[i], prev->L[i]);
    for (long i = 0; i < prev->n; i++)
        for (long j = i; j < prev->n; j++) {
            int s = prev->L[i] + prev->L[j];
            if (s > maxL) continue;
            hm_min(out, prev->f[i] & prev->f[j], s);
            hm_min(out, prev->f[i] | prev->f[j], s);
        }
}

// ---------------- normalised small formulas ----------------
// all functions of formulas with exactly a leaves whose literal sequence
// (left to right) has variables in first-occurrence order 0,1,2,... and
// positive first occurrences; later occurrences of a variable: any polarity.

static u64 seqlit[8];
static int fset(int i, int j, u64* out) {   // functions over leaves seqlit[i..j-1], any shape/gates
    if (j - i == 1) { out[0] = seqlit[i]; return 1; }
    int n = 0;
    for (int k = i + 1; k < j; k++) {
        u64 A[4096], B[4096];
        int na = fset(i, k, A), nb = fset(k, j, B);
        for (int x = 0; x < na; x++) for (int y = 0; y < nb; y++) {
            u64 c[2] = {A[x] & B[y], A[x] | B[y]};
            for (int z = 0; z < 2; z++) { int dup = 0; for (int w = 0; w < n; w++) if (out[w] == c[z]) { dup = 1; break; } if (!dup) out[n++] = c[z]; }
        }
    }
    return n;
}
static u64 NA[5][20000]; static int nNA[5];
static void add_NA(int a, u64 f) { for (int w = 0; w < nNA[a]; w++) if (NA[a][w] == f) return; NA[a][nNA[a]++] = f; }
static int seqvar[8], seqpol[8];
static void gen_seq(int a, int pos, int maxv) {
    if (pos == a) {
        for (int i = 0; i < a; i++) seqlit[i] = seqpol[i] ? (~VAR[seqvar[i]] & FULL) : VAR[seqvar[i]];
        u64 out[4096]; int n = fset(0, a, out);
        for (int w = 0; w < n; w++) add_NA(a, out[w]);
        return;
    }
    for (int v = 0; v <= maxv + 1 && v < N; v++) {
        seqvar[pos] = v;
        if (v == maxv + 1) { seqpol[pos] = 0; gen_seq(a, pos + 1, v); }
        else for (int p = 0; p < 2; p++) { seqpol[pos] = p; gen_seq(a, pos + 1, maxv); }
    }
}

static int cmpu64(const void* a, const void* b) { u64 x = *(const u64*)a, y = *(const u64*)b; return x < y ? -1 : x > y; }

int main(int argc, char** argv) {
    N = atoi(argv[1]); P = 1 << N;
    FULL = (P == 64) ? ~0ULL : ((1ULL << P) - 1);
    for (int i = 0; i < N; i++) { VAR[i] = 0; for (int t = 0; t < P; t++) if ((t >> i) & 1) VAR[i] |= 1ULL << t; }
    // depth closures D0..D3 (min leaves), values capped at 8 (enough: depth-3 formulas have <= 8 leaves)
    HM H[5]; List Lst[5];
    size_t caps[7] = {0, 0, 0, 0, 1u << 22, 1u << 24, 1u << 25};
    hm_init(&H[0], 64);
    for (int i = 0; i < N; i++) { hm_min(&H[0], VAR[i], 1); hm_min(&H[0], ~VAR[i] & FULL, 1); }
    Lst[0] = list_of(&H[0]);
    for (int d = 1; d <= 3; d++) {
        hm_init(&H[d], d < 3 ? (1u << 20) : caps[N]);
        next_level(&H[d], &Lst[d - 1], 1 << d);
        Lst[d] = list_of(&H[d]);
        fprintf(stderr, "N=%d depth<=%d functions: %ld\n", N, d, Lst[d].n);
    }
    if (argc > 2 && !strcmp(argv[2], "closure4")) {
        if (N != 4) return 1;
        hm_init(&H[4], 1u << 18);
        next_level(&H[4], &Lst[3], 16);
        fprintf(stderr, "N=4 depth<=4 functions: %zu\n", H[4].n);
        for (u64 f = 0; f < 65536; f++) {
            int D = -1, L = -1;
            for (int d = 0; d <= 4; d++) { long i = hm_find(&H[d], f); if (i >= 0) { D = d; L = H[d].v[i]; break; } }
            if (D < 0) D = 5;
            printf("%04llx %d %d\n", (unsigned long long)f, D, L);
        }
        return 0;
    }
    // census mode
    for (int a = 1; a <= 4; a++) { nNA[a] = 0; gen_seq(a, 0, -1); fprintf(stderr, "normalised %d-leaf formula functions: %d\n", a, nNA[a]); }
    long cnt[9] = {0};
    for (long i = 0; i < Lst[3].n; i++) cnt[Lst[3].L[i]]++;
    for (int s = 1; s <= 8; s++) fprintf(stderr, "  L3 = %d: %ld functions\n", s, cnt[s]);
    HM C; hm_init(&C, N == 6 ? (1u << 26) : (1u << 22));
    long combos = 0;
    for (int a = 1; a <= 4; a++)
        for (int x = 0; x < nNA[a]; x++) {
            u64 A = NA[a][x];
            for (long i = 0; i < Lst[3].n; i++) {
                int s = a + Lst[3].L[i];
                if (s > 8) continue;
                u64 B = Lst[3].f[i];
                u64 c[2] = {A & B, A | B};
                for (int z = 0; z < 2; z++) {
                    combos++;
                    if (hm_find(&H[3], c[z]) >= 0) continue;     // depth <= 3
                    if (!fullsupport(c[z])) continue;
                    hm_min(&C, c[z], s);
                }
            }
        }
    fprintf(stderr, "combos %ld; full-support D=4 candidates: %zu\n", combos, C.n);
    // classes by orbit enumeration (perm via Heap's algorithm with variable swaps, negations by Gray code)
    long nclasses = 0, orbit_total = 0;
    size_t G = 1; for (int i = 2; i <= N; i++) G *= i; G *= (size_t)P / 1 > 0 ? (1u << N) : 1; G *= 2;
    u64* orb = malloc(G * 8);
    uint8_t* vis = calloc(C.cap, 1);
    for (size_t ci = 0; ci < C.cap; ci++) {
        if (!C.used[ci] || vis[ci]) continue;
        u64 f = C.k[ci];
        size_t no = 0;
        int c[6] = {0};
        u64 h = f;
        // process block for current permutation
        #define BLOCK() do { u64 hh = h; for (int k = 0; k < (1 << N); k++) { if (k) hh = negv(hh, __builtin_ctz(k)); orb[no++] = hh; orb[no++] = ~hh & FULL; } } while (0)
        BLOCK();
        int i = 1;
        while (i < N) {
            if (c[i] < i) {
                if (i % 2 == 0) h = swapv(h, 0, i); else h = swapv(h, c[i], i);
                BLOCK();
                c[i]++; i = 1;
            } else { c[i] = 0; i++; }
        }
        if (no != G) { fprintf(stderr, "orbit enumeration size %zu != %zu\n", no, G); return 4; }
        qsort(orb, no, 8, cmpu64);
        size_t u = 0; for (size_t t = 0; t < no; t++) if (t == 0 || orb[t] != orb[t - 1]) orb[u++] = orb[t];
        int minL = 99; long incand = 0;
        for (size_t t = 0; t < u; t++) {
            long j = hm_find(&C, orb[t]);
            if (j >= 0) { vis[j] = 1; incand++; if (C.v[j] < minL) minL = C.v[j]; }
            if (hm_find(&H[3], orb[t]) >= 0) { fprintf(stderr, "orbit meets depth<=3 set?!\n"); return 5; }
        }
        printf("%0*llx %d %zu\n", P / 4, (unsigned long long)orb[0], minL, u);
        nclasses++; orbit_total += (long)u;
    }
    fprintf(stderr, "NPN classes: %ld; total functions in these classes: %ld; group size %zu\n", nclasses, orbit_total, G);
    return 0;
}
```

</details>
