# Mathematical Foundations

Status: **reference notes (established mathematics)**. Nothing in this file is
original; it fixes definitions and conventions used everywhere else in the
repository. Standard references: Arora & Barak (2009), Sipser (3rd ed.),
Jukna, *Boolean Function Complexity* (2012), Wigderson, *Mathematics and
Computation* (2019).

---

## 1. Models of computation

* **Deterministic Turing machine (DTM)** — multi-tape, finite alphabet. Running
  time `T_M(n)` = maximum number of steps over all inputs of length `n`
  (**worst case**).
* **Nondeterministic Turing machine (NTM)** — accepts `x` iff *some*
  computation path accepts.
* Robustness: all "reasonable" deterministic sequential models (multi-tape TMs,
  RAMs with logarithmic cost, etc.) simulate one another with polynomial
  overhead, so P is model-independent within this family. (Unit-cost RAMs with
  unbounded-size arithmetic are *not* reasonable in this sense.)

## 2. Complexity classes

* `P = ⋃_k DTIME(n^k)`.
* `NP = ⋃_k NTIME(n^k)`. Equivalent verifier definition: `L ∈ NP` iff there is
  a polynomial `p` and a polynomial-time DTM `V` such that
  `x ∈ L ⇔ ∃ w, |w| ≤ p(|x|), V(x,w) = 1`.
* `coNP = { L̄ : L ∈ NP }`. `P ⊆ NP ∩ coNP`.
* `PSPACE`, `EXP`; known: `P ⊆ NP ⊆ PSPACE ⊆ EXP` and `P ⊊ EXP` (time hierarchy).
  Hence at least one inclusion in `P ⊆ NP ⊆ PSPACE ⊆ EXP` is strict, but we
  do not know which.
* `P/poly` — languages decided by polynomial-size Boolean circuit families
  (non-uniform). `P ⊆ P/poly`. **Therefore `NP ⊄ P/poly` implies `P ≠ NP`.**
  (Karp–Lipton: if `NP ⊆ P/poly` then PH collapses to `Σ₂`.)
* `NC¹` — polynomial-size, `O(log n)`-depth fan-in-2 circuits; equivalently
  (non-uniformly) polynomial-size formulas (Spira). Uniform (e.g.
  DLOGTIME-uniform) `NC¹ ⊆ L ⊆ P`; non-uniform `NC¹ ⊆ L/poly`.
* `AC⁰` — constant-depth, polynomial-size, unbounded fan-in AND/OR/NOT.
  `ACC⁰` adds MOD_m gates.

## 3. Reductions and completeness

* Karp (many-one) polynomial-time reduction: `A ≤_p B` iff there is a
  poly-time `r` with `x ∈ A ⇔ r(x) ∈ B`.
* `B` is **NP-hard** if `A ≤_p B` for all `A ∈ NP`; **NP-complete** if
  additionally `B ∈ NP`.
* **Cook–Levin theorem**: SAT (and 3-SAT) is NP-complete (Cook 1971; Levin
  1973). Karp (1972): 21 further NP-complete problems.
* **Key consequences (exactly as required by the research brief):**
  * If *any* NP-complete problem has a deterministic polynomial-time algorithm
    that is correct on **every** instance, then P = NP.
  * If *some* NP-complete problem has **no** deterministic polynomial-time
    algorithm, then P ≠ NP (and then no NP-complete problem is in P).
* **Ladner (1975)**: if P ≠ NP there exist NP-intermediate problems (in NP,
  not in P, not NP-complete). Thus "hard" ≠ "NP-complete".

## 4. Boolean circuits and formulas (finite-level notions used in experiments)

* A **Boolean function** `f : {0,1}^n → {0,1}`; there are `2^(2^n)` of them.
* **Circuit** over a basis `B` of gates: a DAG; **size** = number of gates.
  * `B₂` = all 16 binary functions. `U₂` = `B₂` minus {XOR, XNOR}
    (the De Morgan basis with free negations).
  * `C_B(f)` = minimum size.
* **Formula** = circuit whose gates have fan-out 1 (a tree). De Morgan formulas:
  AND/OR gates, leaves are literals `x_i, ¬x_i`.
  * `L(f)` = minimum number of leaves; `D(f)` = minimum depth.
  * `D(f) ≥ ⌈log₂ L(f)⌉`, and (Spira 1971) `D(f) = O(log L(f))`.
* **Shannon (1949) counting**: almost all `f` on `n` variables need circuits of
  size `Ω(2^n / n)`; Lupanov: `O(2^n / n)` suffices for every `f`. The
  difficulty is proving lower bounds for **explicit** functions (e.g. functions
  in NP).
* **Best known explicit lower bounds** (general circuits over `B₂`, for
  functions in P/NP): about `3.1n − o(n)` (Li & Yang, STOC 2022, for affine
  dispersers), improving `(3 + 1/86)n` (Find–Golovnev–Hirsch–Kulikov, FOCS
  2016) and Blum's `3n − o(n)` (1984). De Morgan formulas: `n^(3−o(1))`
  (Andreev's function; Håstad 1998, Tal 2014). These are astronomically far
  from the superpolynomial bounds needed for `NP ⊄ P/poly`.

## 5. Karchmer–Wigderson games (used in `approaches/A2_krw_composition.md`)

For a non-constant `f`, the KW relation `KW_f ⊆ f⁻¹(1) × f⁻¹(0) × [n]`
contains `(x, y, i)` iff `x_i ≠ y_i`. Alice holds `x ∈ f⁻¹(1)`, Bob holds
`y ∈ f⁻¹(0)`; they must agree on such an `i`.

**Theorem (Karchmer–Wigderson 1990).** `D(f) = CC(KW_f)` (deterministic
communication complexity), and `L(f)` equals the minimum number of leaves of
a protocol tree for `KW_f`.

**Block composition.** For `f : {0,1}^k → {0,1}` and `g : {0,1}^m → {0,1}`,
`(f ∘ g)(x¹,…,x^k) = f(g(x¹),…,g(x^k))`. Trivially
`D(f ∘ g) ≤ D(f) + D(g)`.

**KRW conjecture (Karchmer–Raz–Wigderson 1995), informal:**
`D(f ∘ g) ≈ D(f) + D(g)`. KRW showed that (a suitable form of) it implies
`P ⊄ NC¹` — a major open separation in the same spirit as P ≠ NP but
logically independent of it as far as is known (neither implies the other);
it would not resolve P vs NP.

## 6. Proof complexity (used in roadmap)

* A **propositional proof system** is a poly-time onto map from strings to
  tautologies. Cook–Reckhow (1979): `NP = coNP` iff some proof system is
  polynomially bounded. Superpolynomial lower bounds for *all* proof systems
  would give `NP ≠ coNP`, hence `P ≠ NP`.
* Resolution: exponential lower bounds for the pigeonhole principle (Haken
  1985). Lower bounds for Frege systems remain open.

## 7. Worst case vs. heuristics (operational definitions for this project)

* An algorithm "solves SAT in polynomial time" only if a **proof** shows
  `T(n) ≤ c·n^k` for **all** inputs of length `n`. Empirical scaling on
  benchmark families is **not** evidence of this.
* Average-case tractability (e.g. random 3-SAT below the threshold) and
  restricted-model lower bounds (monotone, AC⁰, resolution, bounded depth) are
  **not** resolutions of P vs NP.
