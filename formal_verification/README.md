# Formal verification

## What "verified" means in this repository

| Claim type | Evidence required | What it does **not** establish |
|---|---|---|
| Upper bound (a circuit/formula exists) | An explicit circuit/formula, re-evaluated on **all** 2^n inputs by code independent of the SAT encoding (`simulate`, `eval_tree`) | — |
| Lower bound (no circuit/formula of size/depth ≤ s) | (a) UNSAT answer, **plus** (b) a DRUP proof checked by `tools/drup_check`, **and/or** (c) agreement with an independent exhaustive program (`brute_circuits`, `depth_closure`, `size_closure`) | Correctness of the CNF *generator* is not formally proved; it is validated by exhaustive agreement on all functions with n ≤ 4 (n ≤ 3 for U₂ circuits), and by the soundness arguments in each module docstring |
| Mathematical lemma | Written proof in the relevant `approaches/` document, adversarially reviewed | Not machine-checked (Lean unavailable in session 1) |

## Trusted computing base for certified lower bounds

1. `tools/drup_check/drup_check.cpp` (~200 lines; soundness argument in its
   header; deletions are ignored, which is sound).
2. The CNF generator for the specific encoding (`circuit_sat.build_cnf`,
   `formula_sat.depth_cnf`) and the semantic argument that the CNF is
   satisfiable iff the object exists (module docstrings).
3. The C++ compiler and Python interpreter.

The SAT solvers (CaDiCaL, Glucose via PySAT) are **not** trusted: their UNSAT
answers count only after the DRUP proof is checked.

## Lean / proof assistants

Session 1 could not install Lean 4 (elan installer refused by the session
permission policy). Planned once available:

* formalise the KW-game ⇔ depth correspondence for finite functions only as
  far as needed to state the experiments' theorems;
* formalise Lemma 1 (size additivity) — short and a good first target;
* a verified checker for the specific CNF generators (e.g. prove in Lean that
  the CNF is UNSAT iff no depth-d complete tree computes f on the point set),
  which would close gap 2 above.
