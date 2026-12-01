# A1 — Exact circuit complexity of small Boolean functions

**Level:** 1–2 for the finite statements (validated computations); Level 0 as
a route toward P vs NP (finite data cannot prove asymptotic lower bounds).

## 1. Question

Compute `C_B(f)`, the exact minimum number of gates of a circuit over basis
`B ∈ {B₂, U₂}` computing `f`, for small `n`, with *independently checkable*
evidence for both the upper bound (an explicit circuit) and the lower bound
(an UNSAT certificate or an independent exhaustive search).

## 2. Why it matters (and why it does not resolve anything by itself)

* The best explicit lower bound for general circuits is only about `3.1n`
  (Li–Yang 2022). Gate-elimination proofs are tuned by case analysis on small
  configurations; exact small-`n` data are the ground truth those case
  analyses must respect.
* Exact data identify which explicit functions are hardest at small `n` and
  can falsify proposed inequalities (e.g. conjectured gate-elimination
  invariants).
* **Limitation:** for every fixed `n` the question is a finite computation;
  no amount of such data implies a superpolynomial (or even super-linear)
  asymptotic lower bound. Results here are inputs to theory, not theory.

## 3. What is already known

* Knuth (TAOCP 4A §7.1.2) computed `C_{B₂}` for all 4-input functions (222 NPN
  classes, maximum 7). The first entries of the distribution (2, 2, 5, 20, 34,
  75 classes at costs 0–5) are quoted in Soeken et al. (ISMVL 2017).
* Schnorr (1974): `C_{U₂}(XOR_n) = 3(n−1)`.
* SAT-based exact synthesis: Kojevnikov–Kulikov–Yaroslavtsev (SAT 2009) and
  the EPFL exact-synthesis line; Kulikov and coauthors have computed many
  small circuits.

## 4. Method (implemented)

* `tools/circuit_sat.py` — SAT encoding (see module docstring for the full
  argument):
  * gates restricted to *normal* non-degenerate functions (`g(0,0)=0`), target
    `f ⊕ f(0)`; justified because B₂ and U₂ are closed under negating gate
    inputs/outputs, so negations can be pushed to the output without changing
    the gate count;
  * symmetry restriction: no dead gates (sound for the minimum).
  * **Non-monotonicity caveat (found by the session-1 adversarial review):**
    the CNF says "exactly s gates, output last, no other dead gates", which is
    *not* monotone in s (XOR₃ over B₂: SAT at s = 2, UNSAT at s = 3). The exact
    size is correct only because sizes are scanned upward; a lower bound
    `C(f) ≥ s₀` needs UNSAT (and certificates) for *every* s < s₀. Never use
    bisection or a downward scan with this encoding.
  * Convention: constants and literals (including `¬xᵢ`) have size 0
    (`trivial_size`), as in Knuth's cost convention; in a strict B₂ model `¬xᵢ`
    would cost 1 gate.
* `tools/brute_circuits.cpp` — independent exhaustive enumeration (no SAT, no
  shared code) with two pruning rules whose soundness is proved in the file
  header (no duplicate node functions; canonical greedy topological order).
* `tools/drup_check/drup_check.cpp` — independent forward RUP proof checker
  (≈200 lines, auditable) used to check UNSAT certificates produced by the
  SAT solvers; tested with negative controls (rejects invalid proofs).

## 5. Results (session 1)

All results reproducible with the scripts in `experiments/circuit_size/`.

| Statement | Evidence | Status |
|---|---|---|
| `C_{B₂}(XOR_n) = n − 1`, n = 2..5 | SAT (upper bound by explicit circuit; lower bound trivial: n essential variables need ≥ n−1 binary gates) | Verified (trivial facts — sanity check) |
| `C_{U₂}(XOR_n) = 3(n−1)`, n = 2,3,4 | SAT; reproduces Schnorr's theorem on these sizes | Verified computationally (known theorem) |
| `C_{B₂}(MAJ₃) = C_{U₂}(MAJ₃) = 4` | Explicit 4-gate circuit; DRUP certificates for **every** s = 1, 2, 3 (`certify_circuit_lower_bound`; needed because the exactly-s CNF is not monotone in s); U₂ ≥ B₂ | Verified (certified; also agrees with brute force) |
| n = 3: all 14 NPN classes, both bases | SAT and brute force agree on all 14 (B₂ distribution {0:2,1:2,2:5,3:3,4:2}; U₂ {0:2,1:1,2:2,3:2,4:4,5:1,6:2}) | Verified (two independent methods) |
| n = 4, B₂: all 222 NPN classes | SAT distribution {0:2, 1:2, 2:5, 3:20, 4:34, 5:75, 6:72, 7:12}; maximum 7. Expanded by orbit sizes to all 65536 functions: {0:10, 1:60, 2:456, 3:2474, 4:10624, 5:24184, 6:25008, 7:2720} | **Fully cross-checked**: the independent brute-force enumeration of all circuits with ≤ 7 gates (7341 s; output `results/brute_n4_B2_s7.txt.gz`) reaches all 32,768 normalised functions and agrees with SAT on all 222 classes; its per-function distribution (doubled for output negation) equals the SAT-derived one exactly. First six class counts match the published partial table (Soeken et al.); the per-function counts match Knuth's TAOCP 7.1.2 counts *as recalled from memory by the reviewer agent* — to be checked against the book |
| n = 4, U₂ | see `experiments/circuit_size/results/` (running at time of writing; see RESEARCH_STATE) | In progress |

## 6. Next steps

1. n = 5: exact `C_{B₂}` and `C_{U₂}` for all symmetric functions (MAJ₅,
   MOD₃, thresholds), with DRUP certificates for the lower bounds.
2. Add standard symmetry breaking (ordered independent gates) with a soundness
   proof, to reach n = 5 general classes and sizes ≥ 10.
3. Literature cross-check against published tables (Knuth 7.1.2 full table;
   Kulikov et al.) — needs a source that is reachable from this environment.
