# Known Barriers to Resolving P vs NP

Status: **reference notes (established mathematics)**. Every candidate approach
in `approaches/` must state, explicitly, how it interacts with each barrier
below. An approach that does not say how it avoids a barrier is presumed to be
blocked by it.

---

## 1. Relativization (Baker–Gill–Solovay 1975)

**Theorem.** There exist oracles `A`, `B` with `P^A = NP^A` and `P^B ≠ NP^B`.

**Consequence.** Any proof technique that *relativizes* (remains valid when
every machine is given access to the same arbitrary oracle) cannot resolve
P vs NP in either direction. Pure diagonalization and simulation arguments
(the techniques behind the hierarchy theorems) relativize.

**What escapes it:** arguments that inspect the *internal structure* of
computations — circuit lower bounds, arithmetization (IP = PSPACE is
non-relativizing), proof complexity.

## 2. Natural proofs (Razborov–Rudich 1997)

A property `Γ` of Boolean functions (a set of truth tables) is **natural**
against a class `C` if it is

1. **constructive**: membership of a truth table of length `N = 2^n` is
   decidable in time `poly(N)`;
2. **large**: it holds for at least a `2^(−O(n))` fraction of all functions on
   `n` variables;
3. **useful**: every function with property `Γ` lies outside `C`.

**Theorem.** If pseudorandom function families computable in `C` exist
(e.g. if there are sub-exponentially hard one-way functions, giving PRFs in
`P/poly`), then there is no natural property useful against `C`. In
particular, under widely believed cryptographic assumptions, no natural proof
shows `NP ⊄ P/poly`.

Razborov–Rudich showed that the known superpolynomial lower bounds for
restricted classes (AC⁰ via random restrictions, AC⁰[p] via polynomial
approximation, and others) are natural or naturalizable. (Linear lower bounds
for general circuits, e.g. by gate elimination, are not what the barrier
targets; we make no claim about their naturalness.)

**What escapes it:** non-constructive properties, properties holding for only a
tiny fraction of functions (non-large), or arguments specific to a single
function (e.g. via uniformity/diagonalization — as in Williams' ACC⁰ lower
bound, which combines algorithms with the nondeterministic time hierarchy).

## 3. Algebrization (Aaronson–Wigderson 2008/2009)

Extends relativization to oracles together with their low-degree extensions.
Arithmetization-based techniques (IP = PSPACE, MIP = NEXP, etc.)
algebrize. **Theorem:** resolving P vs NP (and several other questions such as
NEXP vs P/poly) requires non-algebrizing techniques.

## 4. Other documented obstacles (not formal "barriers" for all techniques)

* **Monotone vs. general circuits.** Razborov (1985) and Alon–Boppana (1987)
  give exponential *monotone* lower bounds for CLIQUE; Razborov's approximation
  method is known not to extend to general circuits (Razborov 1989; Tardos'
  function shows monotone and non-monotone complexity can differ
  exponentially).
* **Extended formulations.** Fiorini–Massar–Pokutta–Tiwary–de Wolf
  (STOC 2012 / J.ACM 2015): the TSP, cut and stable-set polytopes have
  exponential extension complexity; Rothvoß (STOC 2014 / J.ACM 2017): even the
  perfect matching polytope (a problem in P). Hence "P = NP via a polynomial-size
  LP for an NP-hard polytope" claims are refuted unconditionally — this is
  the standard refutation of many published "P = NP" LP formulations.
* **Proof-complexity barriers for algorithms.** Lower bounds for resolution
  and related systems imply exponential lower bounds on runs of DPLL/CDCL-style
  SAT algorithms on explicit formulas (e.g. pigeonhole, Tseitin, random
  k-CNF). Any claimed polynomial SAT algorithm whose runs can be simulated in
  such a proof system is refuted.
* **Hardness magnification / locality barrier** (Chen, Hirahara, Oliveira,
  Pich, Rajgopal, Santhanam, ITCS 2020 / J.ACM 2022): many lower-bound
  techniques also prove lower bounds against circuits with small oracle gates
  ("local" techniques), but magnification theorems show such lower bounds
  cannot hold for the problems where magnification applies — so those
  techniques cannot give the magnified consequences.
* **Formula-size techniques.** Subbotovskaya/Khrapchenko/Nechiporuk-type
  methods and the random-restriction shrinkage method top out near `n²`–`n³`
  for De Morgan formulas; the KRW conjecture is the main proposed route beyond.
* **GCT.** Bürgisser–Ikenmeyer–Panova (FOCS 2016 / J.AMS 2019): occurrence
  obstructions cannot separate permanent from determinant in the GCT setting
  (multiplicity obstructions remain possible).

## 5. Checklist applied to every candidate argument in this repository

| Question | Why |
|---|---|
| Does the argument still go through relative to an arbitrary oracle? | If yes, it cannot work (BGS). |
| Does it define a property of truth tables that is poly(2^n)-time decidable and holds for a 2^(-O(n)) fraction of functions? | If yes, it is natural and blocked under standard crypto assumptions. |
| Does it survive low-degree-extension oracles? | If yes, it algebrizes and cannot work. |
| Is the model restricted (monotone, bounded depth, specific proof system, specific algorithm family)? | Then the conclusion is restricted, not P vs NP. |
| For "P = NP" claims: is the bound worst-case, for all inputs, with a proof? Is the LP/SDP size compatible with extension-complexity lower bounds? Do runs simulate in resolution/cutting planes? | Standard failure modes. |
