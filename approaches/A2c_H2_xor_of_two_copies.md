# A2c — H2: the XOR of two disjoint copies

**Statement (H2).** For every non-constant Boolean function `g` and a copy
`g'` of `g` on disjoint variables, `D(g ⊕ g') = D(g) + 2`. This is the exact
(zero-defect) form of the KRW conjecture for the outer function
`f = XOR₂` (`D(XOR₂) = 2`).

**Level:** conjecture (Level 1), with finite evidence below. Opened in
session 2 as the next exact case after H1 (`approaches/A2b_H1_and_of_two_copies.md`).

## 1. Basic facts

* **Upper bound.** `a ⊕ b = (a ∧ ¬b) ∨ (¬a ∧ b)` and `D(¬g) = D(g)` by
  De Morgan, so `D(g ⊕ g') ≤ D(g) + 2`.
* **Invariance.** `¬g ⊕ ¬g' = g ⊕ g'` and `¬g ⊕ g' = ¬(g ⊕ g')`. With input
  NP-transformations applied to both copies, one instance per NPN class
  suffices (no separate "forms").
* **Lemma S for XOR (survival at every input).** Let `φ` be a formula of
  depth `≤ d` for `G = g(x) ⊕ g(y)`. For every `b ∈ {0,1}^m`, substituting
  `y = b` and propagating constants gives a formula of depth `≤ d`
  computing `g(x) ⊕ g(b)`, which is `g` or `¬g`. Since
  `L_{≤d}(¬g) = L_{≤d}(g)` by De Morgan, at least `L_{≤d}(g)` x-leaves
  survive. The same holds for the y-leaves at every `a ∈ {0,1}^m`.
  Unlike AND/OR, **every** input is an anchor. ∎
* **Counting never decides H2.** Refuting depth `d = D + 1` by counting would
  need `2 L_{≤D+1}(g) > 2^{D+1}`. But `L_{≤D+1}(g) ≤ L_{≤D}(g) ≤ 2^D` always.
  So every instance of H2 needs a structural argument; there is no analogue
  of Lemma 1′. Even `D(g ⊕ g') ≥ D(g) + 1` follows from counting only
  when `L_{≤D}(g) > 2^{D−1}`.
* **A root condition, conditional.** Suppose `D(G) ≥ D + 1` is known, for
  instance from a separate UNSAT at depth `D`. Let `φ` have depth `D + 1`.
  * At an OR root, an x-free root child must be `0` at every `y`: if it
    were `1` at some `b`, then `G(·, b)` would be constant.
  * Such a child is therefore useless, and the other child alone would be
    a depth-`D` formula for `G`, a contradiction.
  * The AND root is dual. So both root children must contain x- and
    y-leaves. This is not used in the runs below.

## 2. Computation (`experiments/krw_composition/h2_xor.py`)

*Method.* For each NPN class with full support, let `D` be `D(g)`, given by
an explicit depth-`D` formula checked on all inputs.
* Compute `ℓ = L_{≤D+1}(g)` and DRUP-certify the lower bound.
* Refute depth `D + 1` for `G` using the depth CNF plus survival at all
  `2·2^m` anchors.
* DRUP-certify the refutation.

UNSAT proves `D(G) ≥ D + 2`. Together with the upper bound this gives
`D(G) = D(g) + 2`, and also certifies `D(g) ≥ D`.

*Positive controls* (`h2_xor.py selftest`). At depth `D + 2`, where a
formula exists, the CNF with `ℓ = L_{≤D+2}(g)` is SAT with a verified
formula for 5 small functions (x, AND₂, XOR₂, `x₀ ∨ x₁x₂`, `cat₃`).
Finding depth-5 formulas for `MAJ₃ ⊕ MAJ₃'` (6 variables) did not finish
within 10 min, so larger controls are too slow.

*Results so far:*
* **m = 1, 2:** all 3 classes UNSAT, certified.
* **m = 3** (10 classes):
  * 8 classes are UNSAT, certified (≤ 7 s each).
  * `XOR₃` follows from Khrapchenko: `XOR₃ ⊕ XOR₃' = XOR₆` has
    `L ≥ 36 > 32`, so its depth is at least 6 = D + 2. A survival run is
    in progress.
  * `EXACT1₃` (`D = 4`): the survival run **timed out after 30 min**. In
    session 1 the plain encoding refuted depth 5 after 105 min (solver
    only, not certified). A 3-hour retry with certification is in progress.
* **m = 4, `D(g) ≤ 3`:** **all 57 classes UNSAT, certified** (3 with `D = 2`, 54 with `D = 3`; mean 4.1 s, maximum 13 s; `results/h2_xor_m4_maxD3_shard0.json`). The remaining 151 classes have `D(g) = 4` (149) or `D(g) = 5` (2); a 6-class sample with a 20-min limit is running to test feasibility. Classes with
  `D(g) = 4` would need depth-5 refutations on 8 variables. Judging from
  `EXACT1₃` (6 variables), those are out of reach for this encoding without
  further structure.

## 3. Status and next steps

* H2 holds for every non-constant `g` on ≤ 3 variables:
  * 8 classes by Lemma S for XOR + DRUP;
  * `XOR₃` by Khrapchenko;
  * `EXACT1₃` by an uncertified session-1 solver run (certification
    pending).

  A finite statement; no general claim.
* The survival constraint alone is much weaker for XOR than for AND/OR.
  For `EXACT1₃`, the H1′ instances involving it took about 2 s with Lemma S,
  while the H2 instance did not finish within 30 min. Candidate strengthenings:
  * the root condition above (needs a certified `D(G) ≥ D + 1` first);
  * a root-type refinement in the spirit of Lemma S+. If a root child
    becomes constant, the survivors form a depth-`≤ D` formula, so they
    number at least `L_{≤D}(g)`. Otherwise, at an OR root, they number at
    least `ℓ_∨^{(D+1)}` of `g` or `¬g`.
