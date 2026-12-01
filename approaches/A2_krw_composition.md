# A2 — KRW composition conjecture: exact small-case study

**Level:** 0–1 (exploration with verified finite data). Not a route to a
proof of P ≠ NP by itself: KRW would give `P ⊄ NC¹`.

## 1. Question

For block composition `(f∘g)(x¹,…,x^k) = f(g(x¹),…,g(x^k))`, define the
**defect**

    δ(f,g) = D(f) + D(g) − D(f∘g)   (≥ 0 always, by substitution).

The KRW conjecture asserts `D(f∘g) ≈ D(f) + D(g)`, i.e. the defect is small
relative to `D(g)`. We ask, for all small `f, g`:

1. What is `δ(f,g)` exactly?
2. Which structural features of `f, g` produce `δ > 0`?
3. Do natural finite strengthenings hold — e.g. **H1**: `D(g ∧ g') = D(g)+1`
   for disjoint copies, **H2**: `δ(f,g) ≤ 1` always?

## 2. Known results (see literature DB K1–K12)

* `D(f) = CC(KW_f)` (Karchmer–Wigderson 1990).
* KRW (1995): the conjecture implies `P ⊄ NC¹`.
* Proven special cases: inner function = parity (Håstad's shrinkage, also
  Dinur–Meir via KW games); inner = universal relation (EIRS 2001, HW 1993,
  GMWW 2014/2017); monotone KRW for certain inner functions (de Rezende et al.
  2020); "strong composition" variant (Meir FOCS 2023;
  Chukhin–Kulikov–Mihajlin STACS 2025).
* Status: open (Meir, Simons talk; arXiv:2306.00615).

## 3. Why small cases might be informative

Any proof strategy for KRW that, if correct, would imply an *exact* or
*constant-slack* statement for all `f, g` can be falsified by a single small
counterexample. Exact data also show what slack a correct statement must
allow (e.g. rounding effects of `⌈log₂ ·⌉`).

**Limitation:** small cases cannot confirm the asymptotic conjecture.

## 4. Lemma 1 (proved; standard restriction argument, novelty not claimed)

**Lemma 1.** Let `g : {0,1}^X → {0,1}` and `h : {0,1}^Y → {0,1}` be
non-constant with `X ∩ Y = ∅`, and let `f : {0,1}² → {0,1}` depend on both of
its inputs. Then `L(f(g,h)) ≥ L(g) + L(h)`. For `f = AND` (or OR), equality
holds.

*Proof.* Let `φ` be a minimum De Morgan formula for `F = f(g(x), h(y))`. Since
`f` depends on its first input, there is a bit `c` with `f(·, c)`
non-constant, i.e. `f(z, c) ∈ {z, ¬z}`. Since `h` is non-constant choose `b`
with `h(b) = c`. Then `φ|_{y=b}` computes `g` or `¬g`. Simplifying constants
(a gate with a constant input either becomes constant or equals its other
input) removes every `Y`-leaf and never adds leaves, and the result is not
constant because `g` is not. So the number of `X`-leaves of `φ` is at least
`min(L(g), L(¬g)) = L(g)` (De Morgan: `L(¬g) = L(g)`). Symmetrically for `Y`.
Leaves are partitioned between `X` and `Y`. Equality for AND/OR: substitute
minimum formulas. ∎

**Corollary.** `D(g ∧ g') ≥ ⌈log₂ (2 L(g))⌉ = 1 + ⌈log₂ L(g)⌉`, where `g'`
is a copy of `g` on fresh variables. Hence **H1 holds for every `g` with
`D(g) = ⌈log₂ L(g)⌉`.**

## 5. Computational method

* `tools/formula_sat.py`: exact depth via SAT on complete binary trees of
  depth `d` (padding argument in module docstring), with CEGAR on input
  subsets (an UNSAT answer on a subset is already a valid lower bound;
  SAT answers are verified on all inputs before being accepted).
* Validated against the independent closure program
  `tools/depth_closure.cpp`: identical `D(f)` on all 221 non-constant 4-input
  NPN classes and all non-constant 3-input functions.
* Composition sweep: `experiments/krw_composition/krw_small.py K M`.
  Reductions: `g` up to NPN; `f` up to input permutation and output negation
  only (input negations of `f` are *not* factored out, because they mix `g`
  and `¬g` across blocks).

## 6. Results so far (session 1)

| Sweep | #compositions | Defect distribution | Status |
|---|---|---|---|
| k=2, m=2 | 8 | all δ = 0 | exact |
| k=2, m=3 | 40 | 38 exact δ = 0; XOR₂∘XOR₃ δ = 0 via Khrapchenko (D(XOR₆) = 6); XOR₂∘EXACT1₃: D = 6, δ = 0 (follow-up run, below) | done |
| k=3, m=2 | 68 | 63 exact δ = 0; 5 timeouts, all of the form f∘XOR₂ with D(f) = 4, later settled as D = 6, δ = 0 (below); XNOR₃∘XOR₂ ≅ XOR₆ has δ = 0 via Khrapchenko | done |

No composition with δ > 0 was found among the 116 small compositions tested;
five remained undecided after the sweeps; a 2-hour-per-case follow-up
(`open_defect_cases.py`) settled all five — XOR₂∘EXACT1₃, EXACT1₃∘XOR₂,
00101001∘XOR₂, 01101000∘XOR₂ and 01101011∘XOR₂ — as D = 6, δ = 0 (solver UNSAT
at depth 5 after 38–115 min; not DRUP-certified; see
`results/open_defect_cases.json`). **So all 116 compositions tested have δ = 0.**
These are solver answers only; certifying them is future work.

**Depth/size slack census** (two independent closure programs):
`D(f) − ⌈log₂ L(f)⌉ ∈ {0, 1}` for every non-constant NPN class with n ≤ 4;
slack 1 occurs for 34 NPN classes of 4-input functions: 33 depend on all 4
variables and 1 is the 3-variable class `00010110` (EXACT-1 of 3 bits,
D = 4, L = 8). These 34 classes (each in the AND and the OR form) are the only
candidates for counterexamples to H1 with m ≤ 4.

## 7. Barrier check

* Relativization: KRW is a statement about concrete finite functions and
  communication protocols — non-relativizing in nature.
* Natural proofs: a proof of KRW would need to avoid naturalness when applied
  to give P ⊄ NC¹; the conjecture itself is not a property-based argument.
  Our experiments are finite and not subject to the barrier.
* We do **not** claim any approach to *proving* KRW at this point.

## 8. Next steps

1. Complete k, m ≤ 3 sweep (9-variable compositions; expect timeouts at
   depth ≥ 7 — to be reported as unknown).
2. Run H1 on the 34 slack classes, AND and OR forms (≤ 8-variable instances).
3. For every δ > 0 case: certify the lower bound `D(f∘g) ≥ D(f)+D(g)−δ` with a
   DRUP proof; explain the defect structurally.
4. Formula-size analogue `L(f∘g)` vs `L(f)L(g)`.
