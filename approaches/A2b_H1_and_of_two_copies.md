# A2b — H1: the AND of two disjoint copies

**Statement (H1).** For every non-constant Boolean function `g` and a copy
`g'` of `g` on disjoint variables, `D(g ∧ g') = D(g) + 1`.
(Equivalently, by De Morgan duality, `D(g ∨ g') = D(g) + 1` for every `g` —
as statements over all `g`; per NPN representative both forms must be checked.)

**Level:** conjecture with partial proof (Level 1). H1 is the exact
(zero-slack) form of the KRW conjecture for the outer function `f = AND₂`.
Verified intermediate results (Level 2): H1 for every non-constant `g` on
≤ 4 variables (session 1), and **H1 for every non-constant `g` with
`D(g) ≤ 4`, any number of variables** (session 2; see "Result (session 2)"
in §3 for exactly what it rests on). (Constant `g` must be excluded: with
literal leaves only, `0 = x ∧ ¬x` has depth 1, and so does `0 ∧ 0'`.)

## 1. What is proved

* `D(g ∧ g') ≤ D(g) + 1` — trivial.
* `D(g ∧ g') ≥ D(g)` — restrict `y` to a 1-input of `g'`.
* **Lemma 1** (`A2_krw_composition.md`): `L(g ∧ g') = 2 L(g)`, hence
  `D(g ∧ g') ≥ 1 + ⌈log₂ L(g)⌉`. So **H1 holds for every `g` with
  `D(g) = ⌈log₂ L(g)⌉`.**
* Census: for `n ≤ 4`, every non-constant NPN class has
  `D(g) − ⌈log₂ L(g)⌉ ∈ {0, 1}`; slack 1 for 34 classes (33 depending on all 4
  variables, plus the 3-variable class `00010110`). For a fixed NPN
  representative `g`, `g ∧ g'` and `g ∨ g'` are different instances (output
  negation of `g` is inside its NPN class), so H1 for all `g` on ≤ 4
  variables reduces to 68 finite checks (34 classes × {AND, OR}).

## 2. Computational evidence

`experiments/krw_composition/and_of_copies.py`; results
`results/and_of_copies_M4.json` (AND form) and `results/and_of_copies_M4_OR.json`
(OR form). Over all 221 full-support NPN classes with m ≤ 4, in **each** form:
187 hold automatically (Lemma 1), 32 slack classes hold by solver UNSAT at
depth D(g), and the 2 slack classes with D(g) = 5 timed out in the general
sweep (dedicated run: `h1_depth5_cases.py`). **DRUP certificates** (`certify_lower_bounds.py h1 4`, results in
`results/certificates_h1_M4.json`): **64 of the 68 non-trivial instances
(all 32 slack classes with D(g) ≤ 4, AND and OR forms) are machine-checked** —
for each, a CEGAR point set on which no depth-D(g) formula agrees with `g ∘ g'`,
a DRUP refutation of that CNF, and a `VERIFIED` verdict from our independent
checker. Together with Lemma 1 for the 187 non-slack classes, **H1 is verified
for every g on ≤ 4 variables except the two D(g) = 5 classes**
(`g1 = 0001011001101001`, `g2 = 0001011011101001`); these four instances
timed out with the plain encoding and were settled later (Lemma T and the
structured encoding, §3). Trust base: the CNF generator
(validated against the closure program on all n ≤ 4 functions, but not
formally verified) and the ~250-line checker.

Stress test on caterpillar functions
`x₀ ∨ (x₁ ∧ (x₂ ∨ (x₃ ∧ …)))` (read-once, large depth/size slack):
`experiments/krw_composition/caterpillar_h1.py`.

## 3. Proof attempts (all incomplete — preserved deliberately)

### Attempt 1 — restriction / path structure (partial result)

Let `φ` be a formula of depth `d = D(g)` computing `G = g(x) ∧ g(y)`, if one
exists. Call a node X-type / Y-type / M-type if its subtree has only `x`-leaves
/ only `y`-leaves / both.

**Claim A (proved).** For every `y* ∈ g⁻¹(1)` there is an `x`-leaf `ℓ` at
depth exactly `d` in `φ` such that every sibling subtree along the
root-to-`ℓ` path is non-constant under `y = y*`; in particular no such sibling
is Y-type. Symmetrically for `x*` and a `y`-leaf.

*Proof.* Under `y = y*`, `φ` computes `g`. Simplify constants bottom-up: a
gate with a constant child becomes constant (absorbing value) or is replaced
by its other child (identity value). Every Y-type subtree becomes constant.
The depth of the simplified formula equals the maximum, over surviving
`x`-leaves `ℓ`, of the number of gates on `path(ℓ)` whose sibling subtree is
non-constant under `y*`. That depth is `≥ D(g) = d`, while every path in `φ`
has length `≤ d`; so some `ℓ` has depth `d` and all its path-siblings are
non-constant. ∎

**Consequence.** If `ℓ_X`, `ℓ_Y` are leaves given by Claim A, both children of
their lowest common ancestor are M-type. This constrains `φ` but does not yield
a contradiction: nothing so far prevents mixed subtrees from serving both
restrictions.

**Where it stalls:** Claim A uses one restriction at a time. A contradiction
needs an argument that a *single* restriction choice forces some full-depth
path to lose a gate — e.g. a `y*` making an M-type sibling on every full-depth
`x`-path constant. We found no reason such a `y*` must exist.

### Attempt 2 — save the first bit of the KW protocol

Simulate a depth-`d` protocol `Π` for `KW_G` on inputs `(x, y*)` / `(x', y*)`,
choosing `y*` so that the first message is constant; the rest would be a
depth-`(d−1)` protocol for `KW_g`. This needs a `y*` such that the first
message's partition of `g⁻¹(1) × g⁻¹(1)` (or of Bob's set) contains a full
row `g⁻¹(1) × {y*}` on one side. **Fails:** a partition of a product set need
not contain any full row or column (e.g. a "Latin-square" partition), and
nothing about `Π` forces one.

### Attempt 3 — root case analysis

If the root of `φ` is AND, `G = φ₀ ∧ φ₁` with `depth(φᵢ) ≤ d − 1`, `φᵢ ≥ G`. For
every `x* ∈ g⁻¹(1)`, `uᵢ := φᵢ(x*, ·)` satisfies `u₀ ∧ u₁ = g` and `uᵢ ≠ g`
(else `D(g) ≤ d − 1`), so each `uᵢ` is a strict superset of `g`, and the
"witness" sets `{y ∈ g⁻¹(0) : uᵢ(y) = 1}` are non-empty and disjoint for
`i = 0, 1`. The OR-root case gives the dual statement. **No contradiction
derived:** these are exactly the properties of an optimal AND-rooted formula
for `g` itself, so the product structure must be used more cleverly.

### Attempt 4 — refined counting (size under a depth constraint): provably insufficient

Refinement of Lemma 1: restricting `y = y*` turns a depth-`d` formula for
`g ∧ g'` into a formula for `g` of depth `≤ d` using only `x`-leaves, so
`#x-leaves ≥ L_{≤d}(g)` := least leaf count of a depth-`≤ d` formula for `g`;
likewise for `y`. Hence **H1 holds whenever `L_{≤D(g)}(g) > 2^{D(g)−1}`**
(Lemma 1′, proved by this argument).

**Computation** (`tools/size_depth_closure.cpp`, exhaustive over all 65,534
non-constant 4-input functions; consistent with `depth_closure` and
`size_closure` on every function, 0 mismatches): for **all 34** slack classes,
`L_{≤D(g)}(g) = L(g) ≤ 2^{D(g)−1}`. So Lemma 1′ explains **none** of them:
every non-trivial instance of H1 with `m ≤ 4` lies beyond leaf-counting
arguments of this type (any argument that only counts leaves of restricted
subformulas). Depth-weighted (Kraft-type) counting also fails as stated,
because restrictions shorten root-to-leaf paths, which moves Kraft weights in
the wrong direction.

### Attempt 5 (session 2) — induction on the KW game through partial functions: does not close

*Setting.* A sub-protocol of the KW game for `G = g(x) ∧ g(y)` holds
sub-rectangles, not full preimages. So the natural induction hypothesis is
H1 for **partial functions**. For disjoint non-empty `S₁, Z₁` (x side) and
`S₂, Z₂` (y side), with `Wᵢ = Sᵢ ∪ Zᵢ`:
* Alice holds `S₁ × S₂`;
* Bob holds `(Z₁ × W₂) ∪ (W₁ × Z₂)`;
* the claim is that the depth is at least `d + 1` when
  `D(S₁, Z₁) = D(S₂, Z₂) = d`.

*Data* (`partial_h1.py`, `results/partial_h1_*.json`). For `S₁ = S₂`,
`Z₁ = Z₂`, the claim holds for:
* every NP class of partial functions on m = 2 (10 classes) and m = 3
  (224 classes, depths 0–4);
* both variants of Bob's other copy (`W` or all of `{0,1}^m`).

On 500 random partial functions with m = 4 (each point defined with probability 0.7; depths 0–4, of which 94 have depth 4) it also holds in both variants (`results/partial_h1_sample_m4.json`, seed 2).

*Why the naive induction fails anyway.*
* *Bob's first move.* Suppose Bob speaks first (AND root). He may split
  `Z₁ = Z₁' ∪ Z₁''` and `Z₂ = Z₂' ∪ Z₂''` so that:
  * sub-game 1 is x-hard and y-easy: `D(S₁, Z₁') = d − 1`,
    `D(S₂, Z₂') ≤ d − 2`;
  * sub-game 2 is the reverse.
* *Consistency.* Such a split is consistent with `D(Sᵢ, Zᵢ) = d` on both
  sides. The hypothesis "equal depths ⇒ +1" then gives only `≥ d − 1` for
  each sub-game, so there is no contradiction.
* *What would be needed.* Closing the step requires a lower bound for an
  AND of parts with **unequal** depths, and that is not a function of the
  depths. Both examples below have `D(x) = 0` and `D(g) = 2`:
  * `D(x ∧ y₁ ∧ (y₂ ∨ y₃)) = 2`, via `(x ∧ y₁) ∧ (y₂ ∨ y₃)`;
  * `D(x ∧ (y₁ ∨ (y₂ ∧ y₃))) = 3`: it is read-once with Kraft depth 3,
    and a depth-2 formula would need to be read-once.

So an inductive proof must carry a finer invariant than `D`, for example
the set of achievable leaf-depth profiles. This is the same obstruction that
the direct-sum literature on KRW meets. Recorded as a failed route; the
partial-function data only says the induction hypothesis itself is not
refuted at small sizes.

### Lemma T — the tight case (proved; settles one D = 5 instance)

**Lemma T.** Let `g` be non-constant with `L(g) = 2^{D(g)−1}` (write `D = D(g)`),
and let `g'` be a copy on disjoint variables. If `g` has **no** decomposition
`g = u₁ ∧ u₂` with `L_{≤D−1}(u₁) + L_{≤D−1}(u₂) ≤ L(g)`, then
`D(g ∧ g') = D + 1`. Dually, if `g` has no decomposition `g = w₁ ∨ w₂` with
`L_{≤D−1}(w₁) + L_{≤D−1}(w₂) ≤ L(g)`, then `D(g ∨ g') = D + 1`.

*Proof.* Simplification rules used throughout: substituting constants for
leaves, a gate with an absorbing constant child (0 for AND, 1 for OR) becomes
that constant (its other subtree is deleted), and a gate with an identity
constant child is replaced by its other child. Suppose `φ` has depth `≤ D` and
computes `G = g(x) ∧ g(y)`. By
Lemma 1, `L(G) = 2L(g) = 2^D`, so `φ` has exactly `2^D` leaves: it is the
complete tree of depth `D`, and (restricting `y`, resp. `x`) it has exactly
`L(g)` x-leaves and `L(g)` y-leaves. Let `S = g⁻¹(1)`. For `y* ∈ S`, `φ|_{y=y*}`
computes `g` and simplifies to a formula with at most `L(g)` leaves, hence no
x-leaf is deleted: no gate on a path to an x-leaf is absorbed. Consequently
the simplified formula — the *x-skeleton* `ψ_X` (delete y-only subtrees,
bypass their parents) — is the same for every `y* ∈ S`; likewise a y-skeleton
`ψ_Y` for every `x* ∈ S`.
Let `c₁, c₂` be the root's children (complete subtrees with `2^{D−1} = L(g)`
leaves each). If `c₁` were x-only it would contain all `L(g)` x-leaves, so `c₂`
would be y-only and `ψ_X = c₁` would compute `g` with depth `D − 1`,
contradicting `D(g) = D`; the cases "`c₁` y-only" and "`c₂` pure" are the same
with the roles of the children or of x and y swapped. So both `cᵢ` are mixed, the root survives in `ψ_X`,
and `ψ_X = op(ψ_X(c₁), ψ_X(c₂))` with `uᵢ(x) := cᵢ(x, y*)` (all `y* ∈ S`)
computed by `ψ_X(cᵢ)`, of depth `≤ D − 1`, with leaf counts summing to `L(g)`.
Similarly `vᵢ(y) := cᵢ(x*, y)`. For `x*, y* ∈ S`, `uᵢ(x*) = cᵢ(x*, y*) = vᵢ(y*)`,
so each `uᵢ` is constant (= `κᵢ`) on `S`.
If `op = OR`: `g = u₁ ∨ u₂`, so `uᵢ ≤ g`; since `g = 1` on `S`, some `κᵢ = 1`, so
`uᵢ = g` is computed with depth `≤ D − 1` — contradiction. Hence `op = AND` and
`g = u₁ ∧ u₂` with `L_{≤D−1}(u₁) + L_{≤D−1}(u₂) ≤ L(g)`. The OR statement follows
by applying this to `¬g` (De Morgan; `L`, `D`, `L_{≤d}` are invariant under
negation). ∎

*Remark.* Everything up to and including the exclusion of an OR root uses
only tightness (`L(g) = 2^{D−1}`, hence `L(G) = 2^D`) and `D(g) = D`; only the
final step uses the decomposition hypothesis. The structural conditions
(a)–(d) below therefore hold for every tight `g`. The converse of Lemma T is
false: H1 holds for some tight classes that do have decompositions of cost
exactly `L(g)` (e.g. `0000000100111101`, both forms; EXACT-1 on 3 bits).

*Review.* Independent adversarial review (`agents/review_lemma_T.md`):
proof correct (two cosmetic omissions, now fixed), check script and
`size_depth_closure.cpp` correct (reviewer's own closure: 0 mismatches on all
65,534 functions), conditions (a)–(d) valid and reproduced with the
reviewer's own encoding (all four D = 5 instances UNSAT), one miscount
corrected. An AI review is not a substitute for human expert review.

**Application** (exhaustive decomposition search over the closure tables of
`size_depth_closure.cpp`, which agree with two other closure programs on all
65,534 non-constant 4-input functions; script `lemma_t_check.py`, results
`results/lemma_t_check.json`): of the 34 slack classes with m ≤ 4, 28 are
tight; Lemma T proves the AND form for 2 of them and the OR form for 11
(13 instances). Twelve of these (10 with D = 4, 2 with D = 3) independently
confirm the DRUP-certified SAT results (no disagreement). In particular it
**proves H1 in the OR form for the D = 5 class `g1 = 0001011001101001`**,
which the SAT approach could not settle in 1 h. It leaves open
`g1` (AND form) and `g2 = 0001011011101001` (both forms), for which the
required decompositions exist.

**The last three instances** (`h1_depth5_structured.py`). The proof of
Lemma T yields necessary conditions on any depth-`D` formula for `G` in the
tight case: (a) exactly `L(g)` leaves per side; (b) root gate AND (OR form:
OR); (c) both root children mixed; (d) no absorption — a pure subtree whose
sibling contains leaves of the other side evaluates to the identity of the
parent gate at every anchor (`y* ∈ S` resp. `x* ∈ S`). Adding (a)–(d) to the
depth-5 CNF, all three instances become UNSAT in ≈ 15 s each (previously
> 1 h timeouts), and **DRUP proofs for all three were verified** by our
checker (`certify_depth5_structured.py`,
`results/certificates_h1_depth5_structured.json`). Controls: with (a)+(d) only,
the known depth-3 formulas for `XOR₂ ∧ XOR₂'` / `XOR₂ ∨ XOR₂'` are found; with
all constraints the certified-UNSAT EXACT1₃ instances stay UNSAT.

**Status of H1 for m ≤ 4 (both forms, all 221 full-support classes):**
holds in every case. Evidence: Lemma 1 (187 classes); plain-encoding DRUP
certificates (64 instances, independent of Lemma T); Lemma T + closure tables
(g1 OR); structured-encoding DRUP certificates (g1 AND, g2 AND, g2 OR) —
**these last three additionally rely on the correctness of the Lemma T
argument** — a written (not machine-checked) proof that passed an independent
adversarial review (`agents/review_lemma_T.md`).

**Beyond m ≤ 4.** The 8-variable caterpillar `cat₈` is tight (`L = 8 = 2³`,
`D = 4`). The plain encoding timed out (40 min) on both 16-variable instances
`cat₈ ∧ cat₈'` and `cat₈ ∨ cat₈'`; with constraints (a)–(d) both are UNSAT in
seconds, with verified DRUP proofs (`results/certificates_caterpillar8_structured.json`)
— again conditional on Lemma T. (Session 2: `cat₈` now has a SAT-free proof via
Lemma R + Lemma 1′, and `cat₇` — `L = 7`, not tight in the sense of Lemma T —
is settled in both forms by Lemma S and by Lemma T′; see "Session 2" below.)

### Lead — "cross" hard cores (experiment `h1_cross_core.py`)

For anchors `x*, y*` with `g(x*) = g(y*) = c` (`c = 1` for the AND form,
`c = 0` for OR), the **cross** `C = {(x, y*)} ∪ {(x*, y)}` carries two copies of
`g` glued at one point. If no depth-`D(g)` formula agrees with `G` on `C`,
H1 for `g` reduces to a statement about this much smaller partial function.
Data (`results/h1_cross_core_final.json`): 64 of the 68 instances completed
(the run was stopped on the four D = 5 instances, which have no per-call time
limit in this script). Some cross suffices in **49 of 64** (42 of them with a
diagonal anchor `x* = y*`). Strong correlation with tightness: the cross
suffices in **47 of the 52** completed instances of tight classes (`L = 8`) but
only **2 of the 12** instances of non-tight classes (`L = 7`). This matches
Lemma T: in the tight case every leaf is indispensable, and the anchor
restrictions — exactly what the cross contains — already impose the
no-absorption structure. In non-tight cases spare leaves allow
anchor-specific absorption, and hardness needs points off the cross.

**Proposition C (proved; a reformulation).** For a diagonal anchor `a`,
some depth-`≤ d` formula agrees with `G` on the cross `C(a, a)` **iff** there is
a formula `ψ(z)` of depth `≤ d` whose leaves are split into two disjoint sets
`P_X ∪ P_Y` such that fixing every leaf of `P_Y` to its value at `z = a` leaves a
formula computing `g`, and likewise for `P_X`.
*Proof.* Rename `x_i, y_i ↦ z_i` (and back); restricting `y = a` is exactly
fixing the `y`-leaves to their values at `a`. ∎

So "the cross forces `D(g)+1`" means exactly: `g` has no *doubly redundant*
depth-`D(g)` formula (two disjoint leaf sets, each sufficient on its own when
the other is frozen at `a`). This is a clean combinatorial property of `g`
that might be provable for structured families; not pursued further yet.

### Session 2 — beyond tightness: Lemmas T′, R, S

Notation: `L_{≤d}(g)` = least number of leaves of a depth-`≤ d` formula for `g`
(∞ if `d < D(g)`). New tool `tools/formula_sizedepth_sat.py` computes it by
SAT + CEGAR; validated against the exhaustive closure `size_depth_closure`
on all 904 (function, depth) pairs with n = 3 and 900 boundary checks
(`L−1` UNSAT, `L` SAT; 300 random n = 4 functions × 3 depths): 0 mismatches
(`tools/validation/validate_sizedepth.py`, log alongside; a smaller version
runs in `test_tools.py`).

**Lemma T′ (depth-tight version of Lemma T).** Let `g` be non-constant,
`D = D(g)`, and `L_{≤D}(g) ≥ 2^{D−1}`. Then every depth-`≤ D` formula for
`G = g(x) ∧ g(y)` satisfies conditions (a)–(d) above (with `2^{D−1}` leaves per
side), and if `g` has no decomposition `g = u₁ ∧ u₂` with
`L_{≤D−1}(u₁) + L_{≤D−1}(u₂) ≤ 2^{D−1}`, then `D(G) = D + 1`. Dually for OR.
(If `L_{≤D}(g) > 2^{D−1}`, no depth-`D` formula for `G` exists at all, by
Lemma 1′, and the statement is vacuous.)

*Proof.* Lemma T uses `L(g)` only through two facts, and both hold for
`L_{≤D}(g)`. (i) Restricting `y = y* ∈ S` turns `φ` into a formula of depth
`≤ D` for `g` whose leaves are among the x-leaves of `φ`; so `φ` has
`≥ L_{≤D}(g) ≥ 2^{D−1}` x-leaves, and likewise y-leaves. Since `φ` has
`≤ 2^D` leaves, it is the complete tree of depth `D` with exactly `2^{D−1}`
leaves per side (and `L_{≤D}(g) = 2^{D−1}`). (ii) The simplified restriction
still has `≥ L_{≤D}(g) = 2^{D−1}` leaves, i.e. *all* x-leaves survive. This is
the no-absorption property, so the x-skeleton is the same for every
`y* ∈ S`. From there the proof of Lemma T goes through verbatim with
`2^{D−1}` in place of `L(g)`: both root children mixed, `uᵢ` constant on `S`,
the OR root excluded, and the decomposition `g = u₁ ∧ u₂` with leaf counts
summing to `2^{D−1}`. ∎

Lemma T is the special case `L(g) = 2^{D−1}` (as `L_{≤D}(g) ≥ L(g)`). For
m ≤ 4 nothing changes (all slack classes have `L_{≤D} = L`), but beyond that
it is strictly more general: `cat₇` has `L = 7` but `L_{≤4} = 8`: `≥ 8` by
Lemma R (below), `≤ 8` by the depth-4 formula
`(x₀ ∨ (x₁∧x₂)) ∨ ((x₁∧x₃) ∧ (x₄ ∨ (x₅∧x₆)))` (checked on all 128 inputs;
found by the reviewer; our SAT run found another 8-leaf formula).
`D(cat₇) ≥ 4` is DRUP-certified and was confirmed by the reviewer with an
exhaustive depth-3 closure (no SAT).
*Review:* checked step by step by an independent adversarial AI agent
(`agents/review_session2_adversarial.md`: correct, including (a)–(d), the OR
root exclusion and the OR form). Not reviewed by a human expert.

**Lemma R (read-once lower bound for caterpillars).** Let `C^∨_1 = C^∧_1 = x₀`,
`C^∨_r = x₀ ∨ C^∧_{r−1}(x₁, …, x_{r−1})`,
`C^∧_r = x₀ ∧ C^∨_{r−1}(x₁, …, x_{r−1})`, and `cat_r = C^∨_r`. Every De Morgan
formula for `C^∨_r` or `C^∧_r` with exactly `r` leaves has depth `r − 1`.
Hence `L_{≤d}(cat_r) ≥ r + 1` for every `d < r − 1`.

*Proof.*
1. *Essential variables.* By induction, `C^∨_r` and `C^∧_r` depend on all
   `r` variables. For `x₀` in `C^∨_r`, set `x₁ = 0`, so that `C^∧_{r−1} = 0`.
   For `xᵢ` with `i ≥ 1`, set `x₀ = 0` and use the induction hypothesis.
   `C^∧_r` is dual.
2. *Reduction.* Any formula for a function with `r` essential variables has
   `≥ r` leaves (so `L_{≤d}(cat_r) ≥ r + 1` once `r`-leaf formulas are ruled
   out at depth `d`), and one with exactly `r` leaves reads each variable
   exactly once. So the root's two
   subformulas compute `h₁(A)` and `h₂(B)` on disjoint non-empty variable
   sets with `A ⊔ B = {x₀, …, x_{r−1}}`. Take `f = C^∨_r` with `r ≥ 2`
   (`C^∧_r` is dual) and `x₀ ∈ A`.
3. *The root is not AND.* Fixing `x₀ = 1` and the rest of `A` arbitrarily
   gives `f = 1` for every value of `B`. So `h₂ ≡ 1`, and `f = h₁(A)` would
   not depend on `B ≠ ∅`.
4. *The root splits off `x₀` alone.* So the root is OR. Suppose
   `A' = A ∖ {x₀} ≠ ∅`. Setting `x₀ = 0` gives
   `C^∧_{r−1}(x₁, …) = h₁(0, A') ∨ h₂(B)`. If `x₁ ∈ A'`, setting `x₁ = 0` makes
   the left side 0, so `h₂ ≡ 0` and `C^∧_{r−1}` would not depend on `B ≠ ∅`.
   If `x₁ ∈ B`, symmetrically `h₁(0, ·) ≡ 0` on the rest of `A'`, and
   `C^∧_{r−1}` would not depend on `A' ≠ ∅`. Hence `A = {x₀}`.
5. *The children.* From `x₀ = 0`: `h₁(0) = 0` (else `C^∧_{r−1} ≡ 1`) and
   `h₂ = C^∧_{r−1}`. The B-child is then an `(r−1)`-leaf formula for
   `C^∧_{r−1}`, which by induction has depth `r − 2`. So `φ` has depth
   `r − 1`. ∎

This is the classical uniqueness of read-once formulas, specialised to
caterpillars and proved here to keep the argument self-contained.

**Corollary (cat₈, SAT-free proof of H1 in both forms).**
* `D(cat₈) ≥ 4`: a depth-3 formula has at most 8 leaves, and by Lemma R an
  8-leaf formula for `cat₈` has depth 7.
* `D(cat₈) ≤ 4`: the formula
  `(((x₆∨x₇)∧(x₁∧x₅))∨((x₁∧x₂)∨(x₀∨x₄)))∧((x₀∨(x₁∧x₂))∨((x₁∧x₃)∨(x₂∧¬x₄)))`
  computes `cat₈`, checked on all 256 inputs.
* `L_{≤4}(cat₈) ≥ 9 > 2³`, by Lemma R.

By Lemma 1′, `D(cat₈ ∧ cat₈') = D(cat₈ ∨ cat₈') = 5`. This replaces the
session-1 argument, which depended on Lemma T plus DRUP. `L_{≤4}(cat₈) ≥ 9` is
also DRUP-certified (`results/h1_structured.json`).

**Lemma S (survival constraints; valid for every g).** Let `D = D(g)` and
`ℓ ≤ L_{≤D}(g)`. Let `φ` be any depth-`≤ D` formula, padded to the complete
tree of depth `D` by `l ↦ (l ∧ l)`, computing `G = g(x) ∧ g(y)`. Then:
* (c) both root children contain x-leaves and y-leaves;
* (s) for every `y* ∈ S`, at least `ℓ` x-leaves survive the substitution
  `y = y*` followed by constant propagation, and symmetrically for y-leaves
  and `x* ∈ S`.

Here `S = g⁻¹(1)`. For the OR form, `G = g(x) ∨ g(y)` and `S = g⁻¹(0)`.

*Proof.*
* (s): the simplified formula computes `g` with depth `≤ D`, and its leaves
  are exactly the survivors.
* (c): an x-free root child is constant under `y = y*`. If that constant is
  absorbing, `G(·, y*) = g` would be constant. If it is the identity, the
  other child would compute `g` with depth `D − 1`.

Padding affects neither argument. ∎

Lemma S is elementary and needs no tightness. Unlike (a)–(d), it does *not*
rely on Lemma T/T′.

*Encoding* (`experiments/krw_composition/h1_survival.py`): for each anchor,
three exact (two-directional) definitions on the complete tree:
* "constant after substitution" (`CF`);
* "killed by an absorbing constant sibling" (`KL`);
* "survives" (`SV`).

These feed a cardinality constraint `≥ ℓ`.

*Self-test* (`h1_survival.py selftest`, rewritten after review finding M1 —
the first version effectively tested the "SAT at the minimum" direction in
only 28 of 300 trials): (1) for 300 random complete trees fixed by
assumptions, with random anchor subsets, the model values of "constant" and
"survives" at **every position and every anchor** equal a direct syntactic
simulation (16,170 node checks, 0 mismatches); (2) on 100 rejection-sampled
trees whose minimum survivor count is ≥ 1, the CNF is SAT at `ℓ = min` and
UNSAT at `ℓ = min + 1` (200 checks, 0 mismatches). The reviewer's own
per-node test (420k node checks) also found 0 mismatches.

*Control* (`h1_survival.py control`, results in
`results/h1_survival_control.json`): at depth `D + 1`, where formulas for `G`
exist, the survival-only CNF **without (c)** (which is valid only at depth
`D(g)`; the reviewer found 486 of 1,016 real depth-`(D+1)` formulas violating
it) must be SAT. **All 12 strictly slack instances (6 classes × 2 forms) are
SAT at depth 5**, each with a decoded formula verified on all inputs
(85–456 s each; `results/h1_survival_control.json`). The reviewer's
independent control was also SAT.

**Results with Lemma S** (`results/h1_survival.json`). Every UNSAT below has
a verified DRUP certificate. The hypotheses `D(g) ≥ D` and `ℓ ≤ L_{≤D}(g)` are
DRUP-certified too.

| Instances | `D` | `ℓ` | Lemma S solve time | Plain encoding (session 1) |
|---|---|---|---|---|
| The 6 strictly slack classes with m ≤ 4 (`L_{≤4} = 7 < 8`), AND and OR forms (12 instances) | 4 | 7 | 1–22 s each, all UNSAT | 35–126 s each |
| `cat₇`, AND form | 4 | 8 | 7 s, UNSAT | timeout (40 min) |
| `cat₇`, OR form | 4 | 8 | 15 s, UNSAT | UNSAT in 23 min (not certified) |
| `g1`, `g2` (D = 5), AND and OR forms (4 instances) | 5 | 16 | **26–34 s each, all UNSAT** (retry with checker v2; the first attempt stalled in v1 on the 2.7M-lemma `ℓ` certificate) | timeout (1 h) |

So the 12 strictly slack instances with m ≤ 4, `cat₇` in both forms, **and
the four D = 5 instances `g1`, `g2`** now have certified refutations that
depend only on Lemma S. Consequently **H1 for every g on ≤ 4 variables (both
forms) no longer depends on Lemma T**. It rests on:
* Lemma 1 (187 classes);
* 64 plain-encoding DRUP certificates;
* 4 Lemma S DRUP certificates, plus certified `D(g) ≥ 5` and
  `L_{≤5}(g) ≥ 16` (`results/h1_survival_final.json`). For `cat₇` this
removes the dependence on Lemma T′. (The m ≤ 4 instances were already
certified with the plain encoding in session 1; the point here is speed.)
`h1_structured.py`, the Lemma T′ route, also refutes `cat₇` in both forms
(≈ 2 s, DRUP-verified).

**Lemma S+ (root refinement of Lemma S).** For `g` with `D(g) = D ≥ 1` let
`ℓ_∧(g)` be the least number of leaves of a depth-`≤ D` formula for `g` with
an AND root. Equivalently, `ℓ_∧(g) = min{L_{≤D−1}(u) + L_{≤D−1}(v) : g = u ∧ v}`.
Define `ℓ_∨(g)` dually, so that `L_{≤D}(g) = min(ℓ_∧, ℓ_∨)`. Let `φ` be any
depth-`D` formula for `G = g(x) op g(y)` (either form). If the root of `φ` is
an AND gate, then at every anchor at least `ℓ_∧(g)` leaves of the free side
survive; if it is an OR gate, at least `ℓ_∨(g)`. In particular, if
`ℓ_op(g) > 2^{D−1}`, the root of `φ` cannot be `op`: both sides would need
more than `2^{D−1}` leaves.

*Proof.* Substituting the anchor turns `φ` into a depth-`≤ D` formula computing
`g`. Take a root AND with children `c₁, c₂`; OR is dual.
* If `c₁` became the constant 0, `g` would be constant.
* If `c₁` became the constant 1, then `g = c₂|` would have depth `≤ D − 1`.

So both children survive constant propagation. The simplified formula is
`F₁ ∧ F₂` with `depth(Fᵢ) ≤ D − 1` and `g = F₁ ∧ F₂` as functions. Its
leaves, which are exactly the survivors, number at least
`L_{≤D−1}(F₁) + L_{≤D−1}(F₂) ≥ ℓ_∧(g)`. Padding `l ↦ l ∧ l` only adds
survivors and keeps the root. ∎

The proof uses that the formula depth equals `D(g)`. At depth `D + 1` a
child may become the identity constant, so no positive control at `D + 1`
exists for this refinement.

*Encoding and tests* (`experiments/krw_composition/h1_survival_plus.py`):
* *Values.* `ℓ_∧` and `ℓ_∨` are computed by `formula_sizedepth_sat` with the
  root gate fixed. Each UNSAT step is DRUP-certified. A value above
  `2^{D−1}` is recorded only as such.
* *Constraint.* "root = op → #survivors ≥ ℓ_op", per anchor and side. It is
  encoded as a cardinality constraint over the Lemma S survivor indicators
  plus padding variables equivalent to the negated root literal.
* *Self-test.* On 400 random trees fixed by assumptions, with random anchors
  and random bounds, the CNF is SAT exactly when the simulated survivor
  counts satisfy the condition (125 SAT / 275 UNSAT cases, 0 mismatches).
* *Results* (`results/h1_survival_plus.json`):
  * `cat₇` has `ℓ_∨ = 8` and `ℓ_∧ > 8` (certified). So in either form, a
    depth-4 formula for `G` would need an OR root. Both forms are UNSAT under
    S+ in 3 s and 8 s, against 7 s and 15 s with Lemma S, and both are
    certified.
  * The strictly slack class `s4_0` has `ℓ_∧ = ℓ_∨ = 7`, so S+ adds nothing
    there.
  * The refinement can only help where the two root types differ in cost.
    **For `cat₁₁` it does not help:** `ℓ_∧(cat₁₁) = ℓ_∨(cat₁₁) = 14`. Both
    values come from SAT, with a decoded depth-5 formula checked on all
    inputs (3 min). So `cat₁₁` stays open.

**Caterpillars (AND-OR paths)** (`results/caterpillar_sizedepth.json`,
`caterpillar_ld_points.json`, `caterpillar_split.json`,
`h1_structured.json`, `h1_survival.json`):
* **Monotonicity:** `D(cat_r)` is non-decreasing in `r`. Fixing `x_{r−1}` to
  the identity of the last gate turns `cat_r` into `cat_{r−1}`.
* **Upper bounds:** the split identity
  `cat_r = cat_{2k−1}(x₀..x_{2k−2}) ∨ (x₁x₃⋯x_{2k−1} ∧ cat_{r−2k}(x_{2k}..))`
  gives explicit formulas, verified on all inputs, of depth 5 for every
  `11 ≤ r ≤ 16` (and depth 7 for `r = 32`, so the method stops there).

| r | D(cat_r) | L = r vs 2^{D−1} | L_{≤D}(cat_r) | H1 status (both forms) |
|---|---|---|---|---|
| 2, 3, 5, 6, 9, 10 | 1, 2, 3, 3, 4, 4 | r > 2^{D−1} | — | Lemma 1 (no slack) |
| 4 | 3 | = | 4 | m ≤ 4 results (DRUP) |
| 7 | 4 | 7 < 8 | **8** (SAT; ≥ 8 by Lemma R) | depth-tight: Lemma T′ + DRUP, and Lemma S + DRUP |
| 8 | 4 | = 8 | ≥ 9 (Lemma R; DRUP) | **Lemma 1′, SAT-free** |
| 11 | 5 | 11 < 16 | **14** (13 UNSAT with a 643 MB DRUP proof; 14 SAT, with both an AND and an OR root) | **strictly slack; open.** Lemma S with 40 anchors per side timed out on the AND form after 2.3 h of solving (`results/log_h1_survival_cat11_final.txt`); OR form not run (stopped to free CPU). Lemma S+ adds nothing (`ℓ_∧ = ℓ_∨`) |
| 12–14 | 5 | < 16 | ≥ r+1 (Lemma R); ≤ 16 (construction, r = 12) | open |
| 15 | 5 | < 16 | ≥ 16 (Lemma R); ≤ 23 (construction) | open: "≤ 16 leaves at depth 5?" timed out after 3 h (`results/caterpillar_ld_points_final.json`) |
| 16 | 5 | = 16 | ≥ 17 (Lemma R) | **Lemma 1′, SAT-free** (32 variables) |

How the depths are established:
* `D(cat₇..cat₁₀) = 4` and `D(cat₁₁) = 5` come from SAT (CEGAR). The lower
  bounds `D(cat₇) ≥ 4` and `D(cat₁₁) ≥ 5` are DRUP-certified
  (`results/cat11_hypotheses.json`); by monotonicity they give `D ≥ 4` for
  `r = 8..10` and `D ≥ 5` for `r = 12..16`.
* `D(cat₁₆) = 5` is fully by hand: Lemma R gives `≥ 5`, and the construction
  gives `≤ 5`. That makes `cat₁₆` the largest instance of H1 settled here,
  32 variables in `G`, with a short human-checkable proof.

The SAT-free family is exactly the `cat_{2^k}` with `D(cat_{2^k}) = k + 1`.
Since `D(cat_r) = log₂ r + log₂ log₂ r + O(1)` (AND-OR path literature, E5/E6
in the literature DB; not verified by us), this family is finite.

**Result (session 2): H1 holds, in both forms, for every non-constant
Boolean function `g` with `D(g) ≤ 4`, with any number of variables.** That is,
`D(g ∧ g') = D(g ∨ g') = D(g) + 1` whenever `D(g) ≤ 4`, where `g'` is a copy
of `g` on disjoint variables.

*Proof outline.*
1. *Reduction.* H1 is invariant under NPN transformations of `g` (output
   negation swaps the two forms) and under adding or removing inessential
   variables. So it suffices to treat one representative per NPN class,
   on its essential variables, in both forms.
2. *Lemma 1′ and finiteness.* If `L_{≤D}(g) > 2^{D−1}`, Lemma 1′ gives H1.
   Otherwise `g` has at most `2^{D−1}` essential variables (Observation
   below).
   * `D ≤ 2`: no such `g` exists.
   * `D = 3`: such `g` has ≤ 4 variables.
   * `D = 4`: such `g` has `k ≤ 8` essential variables and `L_{≤4}(g) ≤ 8`.
3. *The finite cases, each class in both forms:*

| `k` (essential variables) | Classes | Evidence |
|---|---|---|
| ≤ 4 (and all `D = 3` cases) | m ≤ 4 results | Lemma 1 (187 classes); 64 plain-encoding DRUP certificates (session 1); Lemma S + DRUP for the four `D = 5` instances. Not needed for `D ≤ 4` itself, but part of "all `g` on ≤ 4 variables" |
| 5 | 363 | exhaustive closure census (`slack5_census.cpp`); 726 Lemma S refutations, all DRUP-verified, with certified hypotheses (`results/h1_census5_final.json`) |
| 6 | 716 | exhaustive 64-bit census (`slack_census64.cpp`); 1,432 refutations, all verified (`h1_census6_final.json`); hypotheses certified 716/716 (`hyp_census6_final.json`) |
| 7 | 452 | pattern-enumeration census (`slack_census_patterns.cpp`; reproduces k = 5, 6; independently re-derived by the adversarial review); **904 refutations, all verified** (`h1_census7_final.json`; mean 84 s, maximum 25 min); hypotheses certified 452/452 (`hyp_census7_final.json`) |
| 8 | 133 | **by hand: Lemma K** (no SAT needed). Also computationally: read-once functions of read-once depth 4 (alternating-tree enumeration; count 133 of 261 independently reproduced); 266 Lemma S refutations, all verified (`h1_readonce8_lemmaS_final.json`); `D(g) ≥ 4` certified; also refuted via Lemma T′ |

*Merging and checking.* The k = 6 and k = 7 shard outputs are merged and
re-checked by `verify_census_results.py`. (The k = 5 records predate its
`all_certificates_verified` field, and k = 8 has its own format. Both were
checked by the second reviewer's independent scripts, see
`agents/review_D4_chain.md`.) For every class, the check confirms:
* both forms are present;
* the parameters match;
* the verdict is UNSAT;
* the certificate is verified;
* the hypothesis certificates are present.

The result is 0 problems for k = 6 and k = 7.

*Lemma 1′ restated in full* (its first proof sits in §3, "Attempt 4").
Let `g` be non-constant with `D = D(g)`, and let `φ` be a formula of depth
`≤ D` for `G = g(x) ∧ g(y)`.
1. Pick `b` with `g(b) = 1`, substitute `y = b`, and propagate constants.
   The result is a formula of depth `≤ D` that computes the non-constant
   `g(x)`.
2. Its leaves are among the x-leaves of `φ`, so `φ` has at least
   `L_{≤D}(g)` x-leaves. Symmetrically it has at least `L_{≤D}(g)` y-leaves.
3. A formula of depth `≤ D` has at most `2^D` leaves. So
   `L_{≤D}(g) > 2^{D−1}` is impossible, and `D(G) ≥ D + 1`.
4. The OR form is the same, with `g(b) = 0`. The upper bound
   `D(G) ≤ D + 1` is trivial.

*What it rests on:*
* the elementary Lemmas 1, 1′ and S. The proofs are written in this file;
  Lemma S was reviewed by an independent AI agent;
* the finiteness observation;
* the census enumerators, which were cross-checked against each other, and
  for k = 7 independently re-derived by a reviewer with unrelated code;
* the CNF generators, exactness-tested against simulators;
* the DRUP checker (`tools/drup_check`, reviewed).

It does **not** use Lemma T or T′.

*What it is not:*
* It is a finite, machine-checked verification modulo short written
  lemmas. It has not been formalised in a proof assistant and has not been
  reviewed by a human expert.
* It does not concern `D(g) ≥ 5`. There the same reduction leaves functions
  with up to 16 essential variables, which is out of reach.
* It is a statement about one special case of the KRW conjecture (outer
  function AND/OR). It says nothing about P vs NP.
* **Novelty unknown:** no reference was found that states it (two web
  searches; arXiv not accessible).

**Theorem-level summary (session 2): H1 holds, in both forms, for every
Boolean function `g` on at most 5 variables with `D(g) ≤ 4`.**
*(Superseded by the result above; kept for the record.)*

*Extended later in session 2:* the k = 6 census and the k = 8 read-once batch
(below) extend this to every `g` with `D(g) ≤ 4` whose number of essential
variables is not 7. In particular it covers every `g` on at most 6
variables. Everything for k ≤ 6 and k = 8 is DRUP-certified and independent
of Lemma T/T′ (for k = 8 the Lemma S certificates were completed in session 2). The case of exactly 7 essential
variables was open at this point; it was closed later in session 2 (see the
result above).

The cases:
* **`D ≤ 2` or no slack:** a slack function with `D ≤ 2` cannot exist, and
  without slack Lemma 1′ applies.
* **`D = 3` with slack:** this forces `≤ 4` leaves, hence `≤ 4` variables.
  Lemma 1 and the 64 plain DRUP certificates of session 1 cover these.
* **`D = 4` with slack, `≤ 4` essential variables:** the same session-1
  evidence.
* **`D = 4` with slack, exactly 5 essential variables:** the 5-variable census
  (`tools/slack5_census.cpp`, exhaustive) and, for each of its 363 classes
  and both forms, Lemma S plus three DRUP certificates.
  * The certificates cover: `D(g) ≥ 4`; `ℓ = L_{≤4}(g)` as a lower bound; and
    UNSAT of the survival CNF for `G`.
  * Data: `results/h1_census5_final.json`. 86 of the 726 instances are
    strictly slack.
  * Mean survival solve 7.8 s, maximum 155 s.

What it rests on:
* the elementary Lemmas 1, 1′ and S (Lemma S was reviewed by an AI agent);
* the census enumerator (cross-checked against the closure data at n = 4,
  and against an independent 64-bit build at n = 5);
* the CNF generators (exactness-tested against simulators);
* the DRUP checker (v1 and v2, both reviewed).

It does **not** use Lemma T or T′. It is a finite statement, verified by
machine apart from the short written lemmas; it has not been formalised in a
proof assistant and has not been reviewed by a human expert.

**Lemma K (many essential variables; all depths).** Let `g` have `k`
essential variables and `D = D(g) ≥ 1`. If `k ≥ 2^{D−1}`, then H1 holds for
`g` in both forms.

*Proof.*
* *Case `k > 2^{D−1}`.* Every formula for `g` reads all `k` variables, so
  `L_{≤D}(g) ≥ k > 2^{D−1}`, and Lemma 1′ applies.
* *Case `k = 2^{D−1}`.* If `L_{≤D}(g) > 2^{D−1}`, Lemma 1′ applies. Otherwise
  `g` has a depth-`D` formula with `2^{D−1} = k` leaves. It reads each
  variable exactly once, so `g` is read-once with read-once depth
  `rd(g) = D` (`rd(g) ≥ D(g) = D`).
  * *Kraft rule.* Read-once formulas of a read-once function are exactly
    the binary refinements of its unique alternating AND/OR tree. This is
    classical uniqueness: see `literature/LITERATURE_DB.md` entry K11,
    cited from background knowledge and not re-verified here. The second
    reviewer also checked the Kraft rule against exhaustive enumeration of
    binary arrangements on small cases. So a node whose children have read-once depths `dᵢ` has
    read-once depth `min{d : Σ 2^{dᵢ} ≤ 2^d}`.
  * Since `rd(g) = D`, the children of the root of `g` satisfy
    `Σ 2^{dᵢ} > 2^{D−1}`.
  * *Root of `g ∧ g'`.* If `g` has an AND root, the AND root of
    `G = g ∧ g'` has the children of both roots, with `Σ > 2^D`. If `g` has
    an OR root, `G`'s root has the children `g`, `g'`, with
    `Σ = 2^{D+1} > 2^D`. Either way `rd(G) ≥ D + 1`.
  * *Contradiction.* A depth-`D` formula for `G` would have at most `2^D`
    leaves on `2^D` essential variables, so it would be read-once of
    depth `D`.
  * The OR form is dual. ∎

So H1 can only fail for `g` with fewer than `2^{D(g)−1}` essential
variables. For `D = 4` this settles the case `k = 8` **by hand, without any
SAT solver**; the 133 classes computed below agree (a direct Kraft
computation gives `rd(G) = 5` for all 133 trees in both forms). It also
covers the SAT-free caterpillar cases. In the finiteness observation below,
the range `k ≤ 2^{D₀−1}` therefore shrinks to `k < 2^{D₀−1}`.

**Observation (finiteness for bounded depth).** If `L_{≤D}(g) > 2^{D−1}`,
H1 holds by Lemma 1′. Otherwise `g` has a formula with `≤ 2^{D−1}` leaves,
hence `≤ 2^{D−1}` essential variables. So, for each fixed `D₀`, the
statement "H1 holds for every Boolean function `g` with `D(g) ≤ D₀`" (any
number of variables) is equivalent to a finite check over functions with at
most `2^{D₀−1}` essential variables that have depth-`D(g)` formulas with
`≤ 2^{D(g)−1}` leaves.

For `D₀ = 3` this is already done: slack with `D = 3` forces `≤ 4` leaves,
hence `≤ 4` variables, which the m ≤ 4 results cover.

For `D₀ = 4` the check covers functions with `k ≤ 8` essential variables and
depth-4 formulas with `≤ 8` leaves:
* `k ≤ 4`: done (m ≤ 4 results).
* `k = 5`: **done** (below). All 726 instances (363 classes × 2 forms) are
  UNSAT under Lemma S, and every certificate is verified.
* `k = 8`: exactly the read-once functions whose read-once depth is 4. They
  are depth-tight, so Lemma T′ applies.
* `k = 6`: exhaustive census done (`tools/slack_census64.cpp`, a 64-bit
  variant that reproduces the n = 5 census exactly). It finds 8,712,476
  depth-≤3 functions; 34,193,408 full-support functions with `D = 4` and
  `L_{≤4} ≤ 8`; **716 NPN classes**: 656 with `L_{≤4} = 8`, 54 with
  `L_{≤4} = 7` and 6 with `L_{≤4} = 6`. Class list:
  `results/slack6_census.txt`. **H1 check done** (`h1_census.py`,
  `results/h1_census6_final.json`): all 1,432 instances (716 classes × 2
  forms) are UNSAT under Lemma S, each with a verified DRUP certificate.
  120 of them are strictly slack. Mean solve 11.3 s, maximum 549 s.
  * *Trust note:* the hypotheses `D(g) ≥ 4` and `L_{≤4}(g) ≥ ℓ` were first
    taken from the exhaustive census (with solver assertions). They were
    then **DRUP-certified for all 716 classes** (`certify_census_hyp.py`,
    `results/hyp_census6_final.json`), so k = 6 now has the same evidence
    level as k = 5.
* `k = 7`: formulas with one repeated read (8 leaves), or read-once with
  7 leaves. A closure over all 7-input functions is too large, so the census
  enumerates formula patterns instead (`tools/slack_census_patterns.cpp`).
  The patterns are shape × gates × restricted growth string × polarities,
  reduced to NPN classes by orbit enumeration.
  * The tool reproduces the k = 5 and k = 6 censuses exactly (as sorted
    files).
  * It finds **452 classes**: 45 with `L_{≤4} = 7` (all read-once of depth 4)
    and 407 with `L_{≤4} = 8`. Class list: `results/slack7_census.txt`.
  * An independent adversarial review re-derived the census exhaustively
    with its own code, which shares nothing with the tool (interval DP, an
    exhaustive `A op B` depth-3 test, stabiliser orbit sizes).
    * Every class is present, and every `L` value and orbit size is correct.
    * No class has `D ≤ 3`.
    * The excluded classes number exactly 64, and each has a depth-3
      formula.
    * See `agents/review_k7_census.md`.
  * **H1 check done:** all 904 instances are UNSAT with verified
    certificates (`results/h1_census7_final.json`), and the hypotheses are
    certified 452/452 (`results/hyp_census7_final.json`).
* `k = 8`: **done** (`h1_readonce8.py`, `results/h1_readonce8_final.json`).
  There are 261 alternating trees with 8 leaves (the series-parallel count),
  and 133 of them have read-once depth exactly 4. For every one of the
  133 classes and both forms:
  * `D(g) ≥ 4` is DRUP-certified;
  * the Lemma T′ structured CNF is UNSAT, with a verified DRUP certificate;
  * the Lemma S survival CNF (`ℓ = 8`) is also UNSAT, and **all 266 Lemma S
    refutations now have verified DRUP certificates**
    (`certify_readonce8_lemmaS.py`, `results/h1_readonce8_lemmaS_final.json`;
    mean 112 s, maximum 287 s per instance).

  So `k = 8` is certified twice: through Lemma T′ and, independently of it,
  through the elementary Lemma S. The hypothesis `ℓ = 8` is trivial here
  (8 essential variables), and `D(g) ≥ 4` is DRUP-certified.

For `D₀ = 5` (up to 16 essential variables) the check is out of reach.

### H1′ — two different functions (stress test, session 2)

**Question (H1′).** For `f`, `g` on disjoint variables with
`D(f) = D(g) = D`, is `D(f ∧ g) = D(f ∨ g) = D + 1`? H1 is the case `g = f`.
If H1′ failed while H1 held, the proof of H1 would have to use that the two
copies are equal.
* *Reduction.* Output negation maps `AND(f, g)` to `OR(¬f, ¬g)`. So over NPN
  representatives four instances per unordered pair suffice: `AND(f,g)`,
  `AND(f,¬g)`, `OR(f,g)` and `OR(f,¬g)`. The diagonal `f = g` adds the new
  cases `AND(g,¬g)` and `OR(g,¬g)`.
* *Lemma S carries over.* The proof of (c) uses `D(f) = D(g) = D`. Each side
  needs at least its own `L_{≤D}` survivors at the anchors of the other
  function.
* *Counting.* It settles every pair with `L_{≤D}(f) + L_{≤D}(g) > 2^D`.

*Generator* (`h1_pairs.py`). It mirrors `survival_cnf`.
* For `f = g` it produces the identical clause list (6 cases checked).
* Asymmetric positive controls are SAT with a verified formula: depth
  `D + 1`, (c) off, `ℓ = L_{≤D+1}`, and `f ≠ g` with `m_f ≠ m_g`
  (12 cases).

*Results, depth 4, all functions on ≤ 4 variables:*
* **All pairs of the 30 classes with `L_{≤4} ≤ 8`.** That is 465 unordered
  pairs including the diagonal, and **1,800 instances**. All are UNSAT
  under Lemma S, each with a verified DRUP certificate
  (`results/h1_pairs_D4_m4_final.json`; mean 2.4 s, maximum 26 s). The
  hypotheses `D = 4` and `L_{≤4} ≥ ℓ` are DRUP-certified for all 30 classes
  (`results/hyp_pairs_D4_m4_classes.json`).
* **The remaining pairs.** `L_{≤4} = 7` (6 classes) against `L_{≤4} = 9`
  (26 classes, from the exhaustive `size_depth_closure 4 4`; that run also
  independently confirms the 30 classes with `L_{≤4} ≤ 8`). All
  **624 instances** are UNSAT with verified certificates
  (`results/h1_pairs_D4_L7xL9_final.json`; mean 1.1 s). The partner
  hypotheses are certified 26/26 (`results/hyp_pairs_D4_L9_partners.json`).
  All other pairs of depth-4 functions on ≤ 4 variables are settled by
  counting.
* **Depth ≤ 3: by hand.**
  * *Depth ≤ 2.* `L_{≤D} ≥ D + 1` gives `L_{≤D}(f) + L_{≤D}(g) > 2^D` for
    `D ≤ 2`, so counting settles these.
  * *Depth 3.* Counting leaves only pairs with `L_{≤3} = 4` on both sides.
    By the closure data, every such function has 4 essential variables, so
    it is read-once with read-once depth 3.
  * A depth-3 formula for `f op g` (8 essential variables, at most
    8 leaves) would be read-once. But the read-once depth of `f op g` is at
    least 4. For example, at an AND root:
    * a read-once AND-tree of depth 3 contributes Kraft weight
      `Σ 2^{dᵢ} > 4` through its root's children;
    * an OR-tree contributes weight 8;
    * so the total exceeds 8.
* **Depth 5:** `g1` and `g2` are the only depth-5 classes on ≤ 4 variables,
  both with `L_{≤5} = 16`. All **8 new instances** are UNSAT with verified
  certificates (`results/h1_pairs_D5_m4_final.json`; 47–81 s each). They are
  `(g1, g2)` in four forms and `(gᵢ, ¬gᵢ)` in two forms each.

*Beyond 4 variables (sample).* 150 random unordered pairs `f ≠ g` from the
k = 5 census (363 classes) were tested, giving **600 instances**. All are
UNSAT under Lemma S with verified certificates
(`results/h1_pairs_k5_sample150_final.json`; seed 1; mean 6.2 s). The
hypotheses of the k = 5 classes are certified (`h1_census5_final.json`).

**Consequence (finite, machine-checked modulo the written Lemma S): H1′ holds
for every pair `f`, `g` of Boolean functions on ≤ 4 variables each with
`D(f) = D(g)`, in both forms and for all output polarities.** In particular
it holds with `g = ¬f`. Within this range, H1 does not depend on the two
copies being equal. This is a stress test only: no general claim, and no
human expert review.

## 4. Relation to known work (to be checked)

* H1 is the exact form of KRW for `f = AND₂`. We did not find a reference
  that proves or refutes it (two web searches only; **not** a novelty claim).
  Search results state that KRW is known for *every* outer `f` when the inner
  function is parity or the universal relation, and (monotone setting) for
  monotone `f` with inner `g` amenable to lifting (de Rezende–Meir–Nordström–
  Pitassi–Robere 2020). None of these covers an *arbitrary* inner `g` with
  `f = AND`, and none is an exact (zero-slack) statement.
* arXiv:2611.36230 ("Solving one of many instances is almost as hard as
  solving one") appears to study a closely related "choose one of two KW
  instances" problem; it could not be read in session 1 (arxiv.org blocked).
  It must be read before any further claim about H1.
* Direct-sum questions for circuit *size* (e.g. whether computing `f` and
  `g` on disjoint inputs needs `C(f) + C(g)` gates) are, to our knowledge,
  subtle and largely open; this is only a heuristic analogy and the precise
  references still need to be collected.
