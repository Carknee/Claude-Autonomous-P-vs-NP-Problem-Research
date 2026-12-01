# Adversarial review, session 2: Lemmas T′, R, S and the new encodings

Date: 2026-12-01. Independent reviewer agent (AI). An AI review does not replace review by a human expert.

**What was reviewed**
- `approaches/A2b_H1_and_of_two_copies.md`, as committed in `8cda649`: Lemma 1′, Lemma T, and the section "Session 2 — beyond tightness: Lemmas T′, R, S".
- `experiments/krw_composition/h1_survival.py`, both as committed and with the later working-tree change that adds the `_CERT_CACHE` in `do_case`.
- `tools/formula_sizedepth_sat.py`.
- `experiments/krw_composition/h1_structured.py`.
- `tools/formula_sat.py` (`depth_cnf`, `decode_tree`, `eval_tree`), only as far as the new code depends on it.
- The results files `results/h1_survival.json` and `results/h1_structured.json`.

**Ground rules I followed**
- I modified no existing repository file and made no commits. This report is the only file I created in the repository.
- I ran repository code only as an imported library or with `selftest`, so nothing was written to `results/`. One exception: the repository's `certify.py` creates temporary directories under `/tmp/pvnp_*` by design.
- All my runs were single-threaded and `nice`d. All finished in under 1 minute except four: 15.8 s and 44.8 s for cat₇, a few minutes in total for the twelve s4 instances, and 6 min for one control run.
- My scripts are in `/tmp/claude-0/-home-user-Claude-Autonomous-P-vs-NP-Problem-Research/a90cbd0c-7bd0-56b2-b7c2-3ae85779010c/scratchpad/review2/`. They are throwaway files and not part of the repository.

## Summary verdict

| Item | Verdict |
|---|---|
| **1. Lemma T′** | **Correct.** I rebuilt every step, including (a)–(d), the exclusion of an OR root and the decomposition conclusion. I also checked the OR form via `¬g` and De Morgan. I found no gap. |
| **2. Lemma R** | **Correct.** I checked the base case, the essential-variable step, steps 3–5 and the duality claim `C^∧_r(x) = ¬C^∨_r(¬x)`. A computer check agrees for every `r ≤ 8` (exhaustive DP over read-once formulas). One tiny notational gap: `C^∨_1` and `C^∧_1` are never defined (minor m6). |
| **2′. Corollary for cat₈** | **Correct, and SAT-free as claimed.** I evaluated the depth-4 formula myself: it agrees with `cat₈` on all 256 inputs. `D(cat₈) ≥ 4` also holds by my exhaustive depth-3 closure, independent of Lemma R. Lemma 1′ applies, so `D(cat₈∧cat₈') = D(cat₈∨cat₈') = 5`. |
| **3. Lemma S** | **Correct.** I checked (s), (c), the padding argument and the OR form (anchors `g⁻¹(0)`). On 1,016 real depth-`(D+1)` formulas for `G`, (s) held with `ℓ = L_{≤D+1}(g)` every time. |
| **4a. `h1_survival.py` (`survival_cnf`, CEGAR, `do_case`)** | **No soundness bug found.** On random trees, CF and SV are exactly right at every node and every anchor (about 440k node checks, 0 mismatches). There are no ID-pool collisions, and the cardinality constraint is exact. Anchor points are always in the point set, and SAT answers are verified on all inputs. The repository self-test is much weaker than the document says (moderate finding M1). |
| **4b. `formula_sizedepth_sat.py`** | **No soundness bug found.** It agrees with my own DP on 480 `(f, d)` pairs with n = 3 and on 60 boundary checks with n = 4. There are no ID collisions. |
| **4c. `h1_structured.py`** | **No soundness bug found.** (a)–(d) are encoded exactly: 900 randomly assigned trees, 0 disagreements, including 150 trees that satisfy all four conditions. One latent ID-collision hazard exists but cannot be reached from the current call paths (minor m2). |
| **5. Independent reproduction** | With my own encoding I get UNSAT, with no shared code, for all 12 strictly slack m ≤ 4 instances and for cat₇ in both forms. The comparison differs from the repository's runs in variable numbering, the phrasing of survival, the cardinality encoding (totalizer instead of sequential counter) and the symmetry breaking. My verdicts are plain solver answers, not DRUP-certified. The control (depth `D+1`, which must be SAT) came out SAT. I confirmed `L_{≤4}(cat₇) = 8`, `D(cat₇) = D(cat₈) = 4`, and `D = 4`, `L_{≤4} = 7` for the six s4 classes, all without SAT. |

**Serious findings: none.** I found nothing that could make a claimed result wrong.
**Moderate findings: one (M1).**
**Minor findings: eight (m1–m8).**

---

## Findings

### Serious

None. Here is what I tried in order to break the claims:
- I looked for an over-strong constraint in each of the three CNF generators: an under-counted survivor, a wrong anchor point, a wrong block or bit convention, a lexicographic symmetry-breaking rule that conflicts with the new constraints, a cardinality constraint pointing the wrong way, or an ID collision.
- I looked for a logical gap in each lemma.
- I tested the generators against my own simulators on fixed trees.
- I reproduced the UNSAT results with an encoding written from scratch.

None of this produced a discrepancy.

### Moderate

**M1. The survival self-test is much weaker than described.** This concerns `h1_survival.selftest` and the document text "*Self-test:* … SAT at ℓ = min survivors and UNSAT at min + 1, matching a direct simulation … in every trial".

The self-test skips the case `ell ≤ 0` (`if ell <= 0: continue`). With its random trees, the minimum number of survivors over the anchors is 0 in **272 of the 300 trials**. I reproduced the same RNG sequence (`review2/selftest_stats.py`) and got this distribution of the minimum: `{0: 272, 1: 15, 2: 8, 3: 3, 4: 1, 6: 1}`.

So "SAT at ℓ = min" was actually run in only **28 of 300 trials**. In the other 272, only "UNSAT at ℓ = 1" was tested. "SAT at ℓ = min" is the check that would catch an *over-strong* encoding, that is, under-counted survivors, which is the failure that could produce a false UNSAT. The test also compares only the minimum over all anchors, so a single anchor that is under-counted while staying above the minimum would go undetected.

- *Effect on results:* none found. My stronger tests close the gap:
  - `review2/check_survival_enc.py` reads CF and SV for *every* node and *every* anchor out of the model and compares them with my own simulator. Over 3,200 random trees (lex symmetry breaking on and off, anchor subsets, depths 1–5) it made about 440k node checks (21,320 + 281,224 + 139,048) with 0 mismatches.
  - `review2/check_survival_card.py` uses 125 trees with at least 2 survivors (52 of them with (c) on). "SAT at the minimum, UNSAT at the minimum + 1" held in 250 of 250 checks.
- *Fix:* compare SV and CF per node, as my script does, or reject-sample trees whose minimum survivor count is at least 1. Also correct the document's description.

### Minor

**m1. The "900 boundary checks" claim cannot be reproduced from the repository.** The document and the commit message say the size-depth tool was validated with "900 boundary checks (`L−1` UNSAT, `L` SAT) on random n = 4 functions". `tools/test_tools.py::test_sizedepth_vs_closure` does **40** (`keys[:40]`), and no script in the repository does 900. Either record the 900-function run or change the text. My own independent check (`review2/check_sizedepth.py`) agrees with the tool: 480 n=3 `(f, d)` pairs, including "no formula of depth ≤ d" cases, and 60 n=4 boundaries, all against my own DP, with 0 mismatches.

**m2. Latent ID collision in `h1_structured.structured_cnf`.** `CardEnc.equals(..., top_id=pool.top)` is called *without* `pool.occupy` or a `pool.top` update. Afterwards, `Y(b_, ys << m)` and `Y(b_, xs)` are fetched with `pool.id`. If an anchor point is missing from `pts`, those calls create **new** IDs that coincide with the counter's auxiliary variables. That would couple unrelated constraints and could produce a false UNSAT.

- Reproduction (`review2/check_structured_pool.py`): with the anchors in `pts`, 0 collisions. With a point set lacking the anchors, 1,024 collisions for each of g1_AND, g2_AND and g2_OR.
- `run_structured` always puts the anchors into `pts`, and `decode_tree` creates no new IDs, so **no current result is affected**. The session-1 file `h1_depth5_structured.py` has the same pattern and is also unaffected.
- Fix: do as `h1_survival.py` already does (`pool.occupy(...)` and `pool.top = max(pool.top, card.nv)`), or assert that every anchor is in `pts`.

**m3. A failed certificate does not stop the verdict.** In `h1_survival.do_case`, a `verified: False` hypothesis certificate (for `D(g) ≥ D` or `L_{≤D}(g) ≥ ℓ`) does not change the output string "UNSAT: D(G) > D, H1 holds (Lemma S)". The flags are stored in the JSON, and all of them are `true` in the current `h1_survival.json`. Still, a reader who sees only the verdict string could be misled. The same holds for the survival certificate itself, and in `h1_structured.do_case`. Suggest making the verdict conditional on every `verified` flag, or asserting them.

**m4. One sentence in the document is now stale.** Line 207 still says "(`cat₇`, L = 7, is not tight; its OR form holds by the plain encoding, its AND form remains undecided.)". The session-2 results settle cat₇_AND twice:
- Lemma S with a verified DRUP proof (`h1_survival.json`);
- Lemma T′ with the structured encoding and a verified DRUP proof (`h1_structured.json`).

My independent encoding also gives UNSAT.

(An earlier working-tree version of §2 also said the D = 5 instances were settled "in session 2, Lemma S". That phrase is gone in the committed version, which is correct: at review time `h1_survival.json` had no g1 or g2 entries; those runs were still queued.)

**m5. "`L_{≤4}(cat₇) = 8` (below)" points to only half of the claim.** The section below gives only `≥ 8` (Lemma R). The upper bound appears only as a boolean in `h1_structured.json` (`"L_le_d_equals_2^(d-1)": true`), and no formula is recorded. `D(cat₇) = 4` is likewise supported only by a SAT certificate.

Both are easy to make SAT-free:
- `(x₀ ∨ (x₁∧x₂)) ∨ ((x₁∧x₃) ∧ (x₄ ∨ (x₅∧x₆)))` has depth 4 and 8 leaves. It agrees with `cat₇` on all 128 inputs (my check).
- `D(cat₇) ≥ 4` holds by exhaustive depth-3 closure: no `a op b` with `a, b` of depth ≤ 2 equals `cat₇` (`review2/check_cat.py`).

These two facts give the Lemma T′ hypothesis for cat₇ without SAT.

**m6. Lemma R notation.** The recursion for `C^∨_2` and `C^∧_2` uses `C^∧_1` and `C^∨_1`, but only `C₁ = x₀` is defined. Add "`C^∨_1 = C^∧_1 = C₁`". Step 2 also uses, without saying so, that a formula for `C_r` has at least `r` leaves, which is needed for the "Hence `L_{≤d}(cat_r) ≥ r+1`" sentence. It is trivial, but worth one clause.

**m7. The "Control" claim cannot be reproduced.** "*Control:* at depth `D + 1` … the survival-only CNF is SAT" has no code path in `h1_survival.py` and no recorded output. I ran my own control instead: `0000011011110110`, OR form, depth 5, ℓ = 7, without (c). It came out SAT. The model was verified on all 256 inputs, and my simulator counts at least 8 survivors at every anchor (`review2/control_d5.log`). Note that "as it must be" is true only for the survival-only CNF. At depth `D+1`, (c) is **not** a valid constraint: 486 of the 1,016 real depth-`(D+1)` formulas I enumerated violate it. So the control must be run with `use_c=False`, and the document should say so.

**m8. Lemma T′ says "Not yet independently reviewed".** This review covers Lemma T′ (§1 below). The label can be updated, keeping the caveat that the review is by an AI.

---

## What I checked and how

### 1. Lemma T′

I rebuilt the proof step by step, under the hypotheses `g` non-constant, `D = D(g)`, `L_{≤D}(g) ≥ 2^{D−1}`.

- **(i) Shape.** For `y* ∈ S` (non-empty), simplifying `φ|_{y=y*}` gives a formula with depth ≤ D whose leaves are surviving x-leaves of `φ`, and it computes `g`. So #x-leaves ≥ `L_{≤D}(g)` ≥ `2^{D−1}`, and the same holds for y-leaves. A tree of depth ≤ D has at most `2^D` leaves, with equality only for the complete tree. So `φ` is complete, with exactly `2^{D−1}` leaves per side, and `L_{≤D}(g) = 2^{D−1}`. ✔ This is the step that replaces Lemma 1 in Lemma T, and it is valid without tightness.
- **(ii) No absorption.** The survivors number at least `L_{≤D}(g) = 2^{D−1}` = #x-leaves, so every x-leaf survives. By induction, a subtree that contains an x-leaf becomes constant only through absorption on a path to one of its x-leaves. So the constant siblings on x-paths are exactly the pure-y subtrees, and they evaluate to the identity element. Hence the skeleton (delete the pure-y subtrees, bypass their parents) does not depend on `y* ∈ S`. ✔ This is exactly condition (d). My exactness test confirmed computationally that "(d)" is equivalent to "all x-leaves survive at every anchor": 600 trees, 0 mismatches.
- **Root children mixed.** If `c₁` were pure x, it would hold all `2^{D−1}` x-leaves, so `c₂` would be pure y. The skeleton would then be `c₁`, of depth `D−1`, computing `g`: a contradiction. The other cases are symmetric. ✔ This is condition (c).
- **`uᵢ` constant on S.** For `x*, y* ∈ S`, `uᵢ(x*) = cᵢ(x*, y*) = vᵢ(y*)`, so each `uᵢ` is constant on `S`. With an OR root, `g = u₁ ∨ u₂` forces some `uᵢ = g` of depth ≤ `D−1`: a contradiction. So the root is AND. ✔ This is condition (b).
- **Decomposition.** `g = u₁ ∧ u₂` with leaf counts summing to `2^{D−1}` and depths ≤ `D−1`. Both `uᵢ` are automatically non-constant: `u₁ ≡ 1` would give `u₂ = g` at depth `D−1`, and `u₁ ≡ 0` would make `g ≡ 0`. ✔
- **OR form.** Applying the lemma to `¬g` and dualising maps (b) to an OR root, (d) to identity 0 for OR gates, and the anchors to `g⁻¹(0)`. This matches `h1_structured.py`. ✔
- **Symmetry breaking.** The lexicographic rule in `depth_cnf(lex_sb=True)` remains sound together with (a)–(d), (c) and (s), because all of these are invariant under swapping the children of any node. ✔

### 2. Lemma R and the cat₈ corollary

- **The written proof.** I checked every step, including both sub-cases of step 4 (`x₁ ∈ A'` and `x₁ ∈ B`) and the `r = 2` edge case (where `A = {x₀}` is forced). Duality holds because `C^∧_r(x) = ¬C^∨_r(¬x)`, and De Morgan dualisation of a formula keeps its shape, depth and leaf count. ✔
- **Computer check** (`review2/check_lemmaR.py`). An exhaustive DP over read-once formulas gives the minimum depth of every read-once function.
  - The DP itself was validated by its counts: 1, 2, 8, 52, 472, 5504 monotone read-once functions (series-parallel numbers), and 2, 8, 64, 832, 15104 read-once functions with negations.
  - For `C^∨_r` and `C^∧_r`, the minimum read-once depth is exactly `r−1` for every `r ≤ 6` with all literals, and for `r = 7, 8` with positive literals. Positive literals are enough there: these functions are monotone and depend on every variable, and a read-once formula is unate with the sign of each literal.
- **cat₈ formula.** Evaluated on all 256 inputs: 0 mismatches. It has depth 4 and 15 leaves.
- **`D(cat₈) ≥ 4` and `D(cat₇) ≥ 4` without Lemma R or SAT.** The depth-≤2 sets have 27,626 functions over 8 variables and 14,506 over 7. No AND or OR of two such functions gives `cat₈` (resp. `cat₇`) (`review2/check_cat.py`).
- **Consequence.** `L_{≤4}(cat₈) ≥ 9 > 8`. Lemma 1′ (re-checked, both forms) gives H1 for cat₈ in both forms. ✔

### 3. Lemma S

- **(s).** The padded tree is itself a depth-D formula computing `G`. Its simplification under `y = y*` (with `g(y*) = 1`, resp. `0` in the OR form) computes `g`, has depth ≤ D, and its leaves are exactly the syntactic survivors. So #survivors ≥ `L_{≤D}(g)` ≥ `ℓ`. Padding a surviving leaf `l ↦ (l∧l)` keeps both copies, and in any case the argument applies directly to the padded formula. ✔
- **(c).** A pure-y root child is constant under `y = y*`. If it is absorbing, `G(·, y*) = g` would be constant. If it is the identity, the other child (depth ≤ `D−1`) would compute `g`. The pure-x case is symmetric with `x* ∈ S`. This uses `D(g) ≥ D` for **both** copies, which holds because both copies are `g`. ✔
- **Test on real formulas** (`review2/check_lemmaS_real.py`). I took 38 (g, form) cases with m ∈ {2, 3}, set `d = D(g)+1`, and enumerated 1,016 distinct formulas for `G` with blocking clauses.
  - (s) held at every anchor with `ℓ = L_{≤d}(g)`, which I computed with my own DP.
  - `survival_cnf(ℓ = L_{≤d}(g), use_c=False)` accepted every one of them.
  - (c) failed in 486 of them, as it may at depth `D+1`. This shows (c) is a real constraint at depth D and not a vacuous one.

### 4. Code

**`survival_cnf`, read line by line:**
- H flags: exact.
- (c): HX and HY at positions 2 and 3.
- Anchor points: side x uses `t = a << m` (x = 0, y = a); side y uses `t = a`. This matches `compose`'s x-block (variables `0..m−1`) and y-block (`m..2m−1`), and the literal-to-variable map `l // 2`.
- `CF(leaf) ↔ ¬H[side]`.
- `AB ↔ (Y(c, t) = absorbing element of the parent)`: all four clauses checked.
- `KL ↔ CF ∧ AB`.
- `CF(v) ↔ BO ∨ KL(c₁) ∨ KL(c₂)`.
- `SV(c) ↔ SV(p) ∧ ¬KL(sib)`.
- `ZZ → SV ∧ H`, which is the right direction for an at-least constraint.
- The value of a constant node at `(0, y*)` equals its constant, because the node's restriction is constant in `x`.
- The `Y` and `A`/`L` keys are the same ones `depth_cnf` uses.
- If an anchor point were absent, the fresh `Y` would be unconstrained, which makes the CNF weaker, not stronger. In any case `run()` always adds every anchor point, and the subset produced by `anchors(..., limit)` is deterministic (`Random(0)`) and identical in `run` and `survival_cnf`.

**`survival_cnf`, dynamic checks:**
- Ran `python3 h1_survival.py selftest`: "300 trials, 0 mismatches". But see M1.
- `review2/check_survival_enc.py`: per-node CF and SV against my simulator; ID-collision check by monkey-patching `CardEnc` to record each `(top_id, nv)` range and verifying that no pool ID falls inside it. Result: 0 mismatches and 0 collisions.
- `review2/check_survival_card.py`: cardinality on trees with at least 2 survivors (M1).
- I reproduced `do_case('s4_4_OR')` through the repository pipeline: all three certificates `VERIFIED`, the same proof sizes as in the committed JSON, and nothing written to `results/`.

**CEGAR loops** (`h1_survival.run`, `h1_structured.run_structured`, `formula_sizedepth_sat.exists`, `formula_sat.depth_at_most`): a SAT answer is accepted only after `eval_tree` or `evaluate` matches on all `2^n` inputs. An UNSAT answer returns the exact CNF, which is then re-solved with a proof and checked by `drup_check`. ✔

**`do_case` hypotheses:**
- `D(g) ≥ D`: DRUP certificate.
- `D(g) ≤ D`: explicit formula.
- `L_{≤D}(g) ≥ ℓ`: DRUP certificate of the size-depth CNF at `ℓ−1`. That CNF is monotone in `s`, so a single certificate is enough. ✔
- The new `_CERT_CACHE` only shares these hypothesis certificates between the AND and OR forms of the same `(g, m, d, ell)`. ✔

**`formula_sizedepth_sat.sizedepth_cnf`:** every constraint is implied by "some formula of depth ≤ d with ≤ s leaves embeds at heap positions". These are: act(1); gate→act; gate→both children active; active child→gate parent; leaf ↔ active ∧ ¬gate; exactly one literal per leaf; gate semantics conditional on gate(v); and `atmost(s)` over the leaf flags with no ID allocated after it. Nothing is over-strong. Dynamic checks: `review2/check_sizedepth.py` (m1) and `review2/check_structured_pool.py` (0 collisions in 50 builds).

**`h1_structured.structured_cnf`:**
- (a): exactly `nleaf/2` HX leaves.
- (b): the root type.
- (c): as above.
- (d): for each gate and each orientation, `HX(a) ∧ ¬HX(b)` implies `Y(b, ys<<m)` = identity, and `HY(a) ∧ ¬HY(b)` implies `Y(b, xs)` = identity.

All of these follow from Lemma T′. Exactness: `review2/check_structured_enc.py` (600 random trees) and `check_structured_enc2.py` (150 trees expected SAT and 150 expected UNSAT, by rejection sampling) both match my own evaluation of (a)–(d). Total 0 disagreements. Pool hazard: m2.

### 5. Independent reproduction (no repository code)

**My encoding** (`review2/my_survival.py`) was written from scratch:
- its own Tseitin clauses and variable numbering;
- survival phrased as `dead(child) ↔ dead(parent) ∨ (const(sib) ∧ val(sib) = absorbing(parent))`;
- `const` computed bottom-up;
- a totalizer cardinality encoding;
- sibling-leaf literal ordering as the only symmetry breaking;
- a CEGAR loop with my own evaluator.

**Sanity checks of the encoding:**
- XOR₂ at d = 2: UNSAT. At d = 3 without (c): SAT for ℓ = 4, UNSAT for ℓ = 5.
- MAJ₃ at d = 4 without (c): SAT for ℓ = 1, 5, 6. With (c), at d = 3: UNSAT.

**Results:**

| Instance | Result |
|---|---|
| s4 classes `0000000101111111`, `…0110101110`, `…0111101011`, `…1111011011`, `…011011110110`, `…011111110010`; both forms, d = 4, ℓ = 7 | **all 12 UNSAT**, 4–22 s each (`s4_mine.log` and the console log) |
| cat₇ OR, d = 4, ℓ = 8 | **UNSAT** (106 points, 15.8 s) |
| cat₇ AND, d = 4, ℓ = 8 | **UNSAT** (189 points, 44.8 s) (`cat7_mine.log`) |
| Control: `0000011011110110` OR, d = 5, ℓ = 7, no (c) | **SAT**; formula verified on all inputs (`control_d5.log`) |

These are solver verdicts, not DRUP-certified on my side. They agree with the repository's DRUP-verified results and share no code with them.

**Hypotheses checked without SAT** (`review2/check_s4.py`, DP over exactly-k-leaf / depth-≤d sets for n = 4):
- My cumulative counts by leaf number (10/58/314/1254/3302/8550/17222 functions with ≤ 1 to ≤ 7 leaves) are consistent with each other.
- For each of the six s4 classes, `D(g) ≥ 4` (none lies in the depth-≤3 set of 17,806 functions), no formula with ≤ 6 leaves and depth ≤ 4 exists, and a 7-leaf depth-4 formula does exist. So `D = 4` and `L_{≤4} = 7`, as `h1_survival.py` assumes.
- cat₁₁: the recorded 14-leaf formula has depth 5 and agrees with `cat₁₁` on all 2,048 inputs. I did not check the lower bound `L_{≤5}(cat₁₁) ≥ 14`; `do_case` will certify it when that run finishes.

## Trust base after this review

The session-2 claims rest on four things:
1. the elementary Lemmas 1′, R, S and T′, which I found correct;
2. the three CNF generators, now exactness-tested against independent simulators;
3. the session-1 `drup_check` checker, which I did not re-review;
4. for the T′-based structured results only, the correctness of Lemma T′.

cat₇ (both forms) and the twelve s4 instances are each supported by a DRUP-verified Lemma S refutation and by my independent, uncertified encoding. cat₇ also has a Lemma T′ structured refutation, and cat₈ is now settled by a written proof alone.
