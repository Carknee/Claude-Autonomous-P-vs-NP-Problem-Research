# A2b — H1: the AND of two disjoint copies

**Statement (H1).** For every non-constant Boolean function `g` and a copy
`g'` of `g` on disjoint variables, `D(g ∧ g') = D(g) + 1`.
(Equivalently, by De Morgan duality, `D(g ∨ g') = D(g) + 1` for every `g` —
as statements over all `g`; per NPN representative both forms must be checked.)

**Level:** conjecture with partial proof (Level 1). H1 is the exact
(zero-slack) form of the KRW conjecture for the outer function `f = AND₂`.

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
(`g1 = 0001011001101001`, `g2 = 0001011011101001`), which remain open (1 h runs
with an extra sound constraint timed out). Trust base: the CNF generator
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
— again conditional on Lemma T. (`cat₇`, L = 7, is not tight; its OR form
holds by the plain encoding, its AND form remains undecided.)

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
