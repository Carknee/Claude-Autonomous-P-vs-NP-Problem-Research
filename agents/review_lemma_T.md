# Adversarial review: Lemma T (tight case of H1)

Date: 2026-12-01. Independent reviewer agent.
Scope: Lemma T and its proof (`approaches/A2b_H1_and_of_two_copies.md`, section "Lemma T"), `experiments/krw_composition/lemma_t_check.py`, `tools/size_depth_closure.cpp`, and the stated applications.
I modified no existing file, made no commits, and used one core (`taskset -c 0`). Every computation finished in under 5 minutes.
I ran the repository script only on a copy in my scratchpad, so `results/lemma_t_check.json` was not overwritten. The copy's output is identical to the committed JSON.
My own programs are in `/tmp/claude-0/-home-user-Claude-Autonomous-P-vs-NP-Problem-Research/a90cbd0c-7bd0-56b2-b7c2-3ae85779010c/scratchpad/rev/`. They are throwaway files and not part of the repository.

## Verdict

| Item | Verdict |
|---|---|
| **Lemma T (AND statement)** | **Correct.** I rebuilt every step and found no gap that affects validity. I found no counterexample. There are two small presentational omissions (see §1). |
| **Lemma T (OR statement via ¬g)** | **Correct.** |
| **`lemma_t_check.py`** | **Correct.** The search is exhaustive, uses `L_{≤D−1}` correctly, handles the OR form via `¬g`, and tests tightness correctly. My independent re-implementation agrees on all 28 tight classes in both forms. |
| **`size_depth_closure.cpp`** | **Correct.** The recursion is right. My independent closure agrees on all 65,534 non-constant 4-input functions: `D`, `L_{≤d}` for `d ≤ 6`, and `L_7 = L` (unbounded). |
| **Application counts (28 tight; 2 AND + 11 OR = 13 instances; g1 OR proved)** | **Confirmed.** |
| **Overstatement** | One wrong sentence: "Twelve of these are D = 4 instances". It should say **10 instances with D = 4 and 2 with D = 3** (the OR forms of `0000000000011111` and `0000000001111111`). The statement that these 12 agree with the DRUP results is still true. |
| **Converse** | Not claimed, and in fact false (examples in §2.5). |

## 1. Rebuilding the proof step by step

Setting: De Morgan formulas with literal leaves, binary AND/OR gates and no constants. Let `g` be non-constant and tight (`L = L(g) = 2^{D−1}`, `D = D(g)`). Let `G = g(x) ∧ g(y)` and `S = g⁻¹(1)`, which is non-empty.

**Step 1. Shape.** `L(G) ≥ 2L(g)` holds by the lower bound in Lemma 1. Restricting `y = b` with `g(b) = 1` leaves a formula with only x-leaves that computes `g`, so there are at least `L` x-leaves; the same holds for y-leaves. A formula of depth `≤ D` has at most `2^D = 2L` leaves. So it has exactly `2^D` leaves, it is the complete tree of depth `D`, and it has exactly `L` x-leaves and `L` y-leaves. Only the lower-bound half of Lemma 1 is needed, and I re-derived it. ✔

**Step 2. Simplification semantics.**
- Constants are removed bottom-up.
- A gate with an absorbing constant child (0 for AND, 1 for OR) becomes that constant.
- A gate with an identity constant child is replaced by its other child.
- A gate with two constant children becomes a constant.

Two consequences follow by induction:
- A subtree that contains an x-leaf becomes constant only if some gate on the path from that leaf has a sibling that simplifies to the absorbing constant.
- A pure-y subtree always becomes a constant.

The simplified formula keeps only surviving x-leaves and computes `g`. So the number of survivors is at least `L`, and it is at most the number of x-leaves, which is `L`. Hence **no x-leaf is deleted**, for every `y* ∈ S`. ✔

Two questions from the brief:
- *Can a subtree with x-leaves become constant without an absorbing constant on a path?* No, by the induction above.
- *Is a subformula that merely computes a constant function (such as `x ∧ ¬x`) a problem?* No. Simplification is syntactic, and the leaf count is all that matters.

**Step 3. The skeleton does not depend on y\*.** Assume no x-leaf is deleted. Then:
- every subtree containing an x-leaf simplifies to a non-constant formula;
- every maximal pure-y subtree is a sibling of a subtree with x-leaves, so it must simplify to the identity of its parent and is bypassed.

The result is therefore the syntactic x-skeleton. It is determined by the tree alone, so **two different `y* ∈ S` cannot give different skeletons**.

I also tested this step by randomised simulation (`skel_test.py`). In 39,047 random formulas over 3+3 variables where no x-leaf is deleted for every `y*` in a random set `S`, there were 0 cases where the simplified formulas differed or computed different functions. ✔

**Step 4. Both root children are mixed.** Each `cᵢ` has `2^{D−1} = L` leaves.
- If `c₁` were x-only, it would hold all `L` x-leaves. Then `ψ_X = c₁` computes `g` at depth `D − 1`, a contradiction.
- *Omission (cosmetic):* the text does not treat the case "`c₁` y-only". That case forces `c₂` to be x-only, so it is the same case with `c₁` and `c₂` swapped. The fix is to write "if some `cᵢ` were pure".

So the root survives in `ψ_X` and `ψ_X = op(ψ_X(c₁), ψ_X(c₂))`. ✔

**Step 5. Depth and leaf bookkeeping.**
- `ψ_X(cᵢ)` is obtained from `cᵢ`, which has depth `D − 1`, only by deleting and bypassing nodes. So its depth is at most `D − 1`.
- It is a genuine constant-free formula, because it contains surviving x-leaves.
- Its leaf counts `ℓ₁ + ℓ₂` add up to exactly `L`.

So `L_{≤D−1}(u₁) + L_{≤D−1}(u₂) ≤ ℓ₁ + ℓ₂ = L`, and `L_{≤D−1}` is the right quantity to use. The skeleton contains no constants. It may use more leaves than the optimum, which only helps the inequality.

`uᵢ` cannot be constant in the AND case:
- `uᵢ = 0` would force `g = 0`.
- `uᵢ = 1` would force `u_{3−i} = g` with `L_{≤D−1}(g) < ∞`, which contradicts `D(g) = D`.

So constants never matter. (The script excludes constants anyway; see §3.) ✔

**Step 6. Consistency.** Fix `x* ∈ S`. As `y*` ranges over `S`, the value `cᵢ(x*, y*)` equals `uᵢ(x*)` and does not depend on `y*`. Fix `y*`; then the value equals `vᵢ(y*)` and does not depend on `x*`. So `cᵢ` is constant on `S × S`, and `uᵢ` is constant on `S`. ✔

**Step 7. The OR root is impossible.** From `g = u₁ ∨ u₂` we get `uᵢ ≤ g`. Since `g = 1` on the non-empty set `S`, some `κᵢ = 1`. Then `uᵢ = g`, computed at depth `≤ D − 1`, a contradiction. This step uses only tightness, not the decomposition hypothesis. ✔

**Step 8. The AND root.** It gives exactly the forbidden decomposition. ✔

**OR statement.** `L`, `D` and `L_{≤d}` are invariant under negation (push negations to the leaves; the tree is unchanged). `g ∨ g' = ¬(¬g ∧ ¬g')`. "`¬g` has no AND-decomposition" is equivalent to "`g` has no OR-decomposition" via `wᵢ = ¬uᵢ`. ✔

**Edge cases.**
- `D = 1` or `D = 2` cannot be tight. `L = 1` means `g` is a literal and `D = 0`. `L = 2` means `D = 1`.
- `D = 3` tight cases do exist: the two read-once caterpillar classes `0000000000011111` and `0000000001111111`, with `L = 4`. The proof works unchanged.
- Inessential variables: `D`, `L` and the existence of a decomposition do not depend on arity. Restrict a decomposition `u₁ ∧ u₂` to a constant on an inessential variable. Neither depth nor leaves increase. A restricted `uᵢ` that became constant would have to be 1, which would give `D(g) ≤ D − 1`.
- Empirical check: the decomposition verdict is invariant over every input-permutation/negation orbit of the 9,712 tight 4-input functions (48 orbits, 0 violations).

## 2. Computational tests (all independent of the repository's SAT and closure code)

### 2.1 Closure tables

`myclosure.cpp` uses a different organisation from `size_depth_closure.cpp`:
- `L_{≤d}` is computed with buckets by cost;
- unbounded `L` is computed by a separate exact-size closure.

On all 65,534 non-constant 4-input functions there were **0 mismatches** with `size_depth_closure 4 7` in `D`, in `L_{≤d}` for `d = D..6`, and in `L_7` versus the true `L`.
- The maximum `L` is 16.
- No function has slack outside {0, 1}.
- 3,264 functions have `L < L_{≤D}`. This does not matter for tight classes, where `L_{≤D} = L`.

### 2.2 Decomposition search

`decomp.py` uses my own NPN canonicalisation. For every tight function, not just class representatives, it enumerates all `u ≥ g` with finite `L_{≤D−1}` and tests pairs `u₁ & u₂ = g`.
- Classes: 34 slack NPN classes and 28 tight ones. The 34 repository records are 34 distinct classes and equal my slack set.
- Verdicts agree with `lemma_t_check.json` on **28/28** tight classes in both forms.
- Minimum decomposition costs: the 13 "proved" instances have minimum cost `L + 1` or `L + 2`. Every other tight instance has a decomposition of cost exactly `L`, so none fails the hypothesis by a wide margin.
- For **g1 OR** the minimum `L_{≤4}(u₁) + L_{≤4}(u₂)` over decompositions of `¬g1` is **17 > 16**. For the AND form of g1 and both forms of g2, the minimum is 16.

### 2.3 m ≤ 3: no instance exists

The only tight class on at most 3 variables is EXACT-1₃ (`00010110`, or `0000001100111100` on 4 inputs). It has decompositions of cost 8 = `L` in both forms. So no `g` on at most 3 variables satisfies Lemma T's hypothesis, and the brute-force test asked for on `m ≤ 3` has nothing to test. I therefore tested on `m = 4`.

### 2.4 Checking the conclusion `D(g op g') = D + 1` on the 13 proved instances

- **D = 3 (2 instances, plus both AND forms as a bonus): exact.** `exact_d3.py` computes the full depth-≤2 set on 8 variables (27,626 functions). It then tests depth-3 membership exhaustively: for an AND root, both children `⊇ G`; for an OR root, both `⊆ G`.
  - `G ∉ R₃` for both classes in both forms. ✔
  - Control: `XOR₂ ∧ XOR₂' ∈ R₃ \ R₂`.
- **D = 4 (10 instances): my own SAT encoding** (`mysat.py`: pysat/CaDiCaL, CEGAR, lex symmetry breaking at every node).
  - The encoding is a complete depth-`d` tree; padding by `l ∧ l` makes it complete for depth `≤ d`.
  - SAT answers are verified on all 256 points.
  - **All 10 are UNSAT at depth 4** (4–18 s each, 32–50 points).
  - Controls: the D = 3 instances are SAT at depth 4, and `XOR₂ ∧ XOR₂'` is SAT at depth 3 and UNSAT at depth 2.
- **D = 5 (g1 OR): not independently confirmed without Lemma T.** Plain encoding plus the Lemma-1 cardinality constraint timed out at 280 s, as expected (the repository needed more than 1 h). This instance therefore rests on the proof, which I find correct, plus the decomposition search, which I reproduced.

Result: **no counterexample.** 12 of the 13 conclusions are confirmed by methods that do not use Lemma T.

### 2.5 The converse is false (not claimed in A2b)

The following instances have decompositions of cost exactly `L`, so Lemma T says nothing about them. Yet my plain encoding shows that H1 holds (UNSAT at depth `D`):
- `0000000100111101`, AND and OR forms;
- `0000000110011111`, OR form;
- EXACT-1₃ (`00010110`, `m = 3`), both forms.

So the hypothesis is sufficient but far from necessary. A2b correctly says "leaves open".

## 3. Review of `lemma_t_check.py` and `size_depth_closure.cpp`

- `load_ld` reads `L_d` for `d = D(f)..7`. `Ld(f, d)` returns `L_d(f)` if `d ≥ D(f)`, and INF otherwise. Constants are absent from the table, so they get INF. This is harmless (Step 5): `u₁ = 1` is skipped, and `u₂ = 1` never fits the budget.
- `D = min(keys)` is correct. `L = L_7` is correct because `L_7 = L` for every function (§2.1).
- The slack test `D == (L−1).bit_length()` is `⌈log₂ L⌉`. Tightness is `L == 2^(D−1)`. Tight implies slack 1, so no tight class is skipped.
- `and_decomp(g, D−1, L)` enumerates **all** `u₁ = g ∪ T` with `T ⊆ g⁻¹(0)`. For each, it enumerates **all** `u₂ = g ∪ T'` with `T' ⊆ u₁⁻¹(0)`. These are exactly the `u₂` with `u₁ ∧ u₂ = g`. The pruning `c₁ ≥ budget → skip` is valid because `L ≥ 1`.
- The OR form calls `and_decomp(¬g)`. ✔
- NPN reduction: the AND verdict is invariant under input permutation and negation (checked empirically), and output negation swaps AND and OR. So checking the representative in both forms covers all `g`. ✔
- `size_depth_closure.cpp`:
  - The recursion `L_d = min(L_{d−1}, min_{a op b = f} L_{d−1}(a) + L_{d−1}(b))` with `L_0 = 1` on literals is exactly the definition.
  - The loop reads only `L[d−1]` and writes `L[d]`.
  - Including constants and the case `a = b` does no harm.
  - With `n = 4` and `maxd = 7` there is no overflow.

## 4. Application claims in A2b

- "28 tight; Lemma T proves AND for 2, OR for 11 (13 instances)": **correct**. AND: `0000000110011111`, `0000001111011110`. OR: the 11 listed in `lemma_t_check.json`.
- "Twelve of these are D = 4 instances": **wrong as stated**. There are 10 with D = 4 and 2 with D = 3. All 12 are among the DRUP-certified instances, and there is no disagreement. RESEARCH_STATE.md:58 ("12 confirm DRUP results") is fine.
- "Proves H1 in the OR form for g1 = 0001011001101001 (D = 5, L = 16)": **follows** from Lemma T and the tables. The minimum cost is 17 > 16, reproduced independently.
- "Leaves open g1 AND, g2 AND/OR (decompositions exist)": **correct** (minimum cost 16 = `L`).

## 5. Related check: structural conditions (a)–(d) in the newer "last three instances" section

A2b now refers to this review for those results, so I checked them briefly. They are outside the four tasks I was given.

**(a)–(d) are valid consequences of the proof.** They are Steps 1, 7, 4 and 2–3 respectively. They use only tightness, not the decomposition hypothesis.
- In particular, (d) is the exact characterisation of "no x-leaf deleted": every maximal pure subtree whose sibling contains leaves of the other side must evaluate to the identity of its parent at every anchor.
- A pure-y subtree's value at `(0, y*)` equals its value at `(x, y*)` for every `x`, so the anchor point `(0, y*)` is legitimate.
- In `h1_depth5_structured.py` I checked:
  - the literal indexing: `2i → x_i`, so `range(2m)` are exactly the x-literals of the low block, consistent with `compose`;
  - that the anchors are included in the point set;
  - that both child orders are encoded;
  - that (a)–(d) are invariant under child swaps, so they are compatible with the lex symmetry breaking;
  - that in the tight case every depth-`D` formula is a genuine complete tree with 32 literal leaves.

**Reproduction.** I added (a)–(d) to **my own** encoding (`mysat_struct.py`). g1 AND, g2 AND, g2 OR and g1 OR are **all UNSAT at depth 5** in 3–5 s each.
- Controls: `XOR₂ ∧ XOR₂'` and `XOR₂ ∨ XOR₂'` are SAT at depth 3 with the constraints.
- `D(cat₈) = 4` is confirmed: UNSAT at depth 3, and a depth-4 formula was found and verified. With `L(cat₈) = 8` (read-once), `cat₈` is tight, so (a)–(d) apply to it as well.

I did **not** check the DRUP certificates, `certify_depth5_structured.py`, the caterpillar structured run, or `depth_closure.cpp` / `size_closure.cpp`.

## 6. Suggested edits (none applied)

1. In the Application paragraph, replace "Twelve of these are D = 4 instances" with "The twelve instances with D ≤ 4 (two with D = 3, ten with D = 4)".
2. In the proof, write "If some `cᵢ` were pure (say x-only; the y-only case is symmetric via `ψ_Y`)…". Also state the simplification rules explicitly, or point to Lemma 1.
3. Optionally, record in the proof that Step 7 and the conditions (a)–(d) use only tightness. The structured SAT results depend on exactly that.
