# Research Roadmap

Last reassessed: 2026-12-02 (session 2; A2b row updated).

**Honest framing.** P vs NP is open. Every known general technique is blocked
by at least one of the barriers in `mathematics/barriers.md`. The realistic
near-term outputs of this project are (i) verified *finite* results and data
that sharpen or refute candidate intermediate conjectures, (ii) carefully
documented failed approaches, and (iii) occasionally a small verified lemma.
Any claim stronger than that must pass the Level 3–5 procedure in
`RESEARCH_STATE.md` §Completion levels.

The two directions (P = NP and P ≠ NP) are both kept open. The roadmap
prioritises the lower-bound direction only because it currently offers
testable intermediate conjectures; a P = NP direction is maintained (A6) with a
strict falsification protocol.

---

## Direction table

| ID | Direction | Target | Barrier status | Value if it works | Confidence it yields *something* verifiable | Next step |
|---|---|---|---|---|---|---|
| A1 | Exact circuit complexity of small functions (SAT + certificates) | Ground-truth data on C(f) for small n; test gate-elimination-type conjectures | Finite computations are not themselves subject to barriers, but they can never prove asymptotic bounds | Infrastructure + data; may suggest which explicit functions are hardest | High (working, validated) | n = 5 symmetric functions; certify lower bounds with DRUP |
| A2 | KRW composition conjecture — exact small-case data | Find/characterise defects δ(f,g) = D(f)+D(g)−D(f∘g); test candidate strengthened forms | KRW is a non-natural, non-relativizing *target* (it is a statement about specific functions); proving it is open for decades | KRW ⇒ P ⊄ NC¹ (a separation logically independent of P ≠ NP as far as known) | Medium for data; very low for a proof | k,m ≤ 3 done: all 116 compositions δ = 0 (solver, not certified); next: DRUP-certify, then k or m = 4 |
| A2b | H1: D(g ∧ g') = D(g)+1 (exact KRW for outer AND/OR) | Session 1: all g on ≤ 4 variables (Level 2). Session 2: Lemmas T′, R, S, S+; **every g with D(g) ≤ 4 (any number of variables; Level 2)**; H1′ for all equal-depth pairs on ≤ 4 variables; caterpillars cat₇, cat₈, cat₁₆; counting proofs provably insufficient; naive induction via partial functions does not close | as A2 | A clean finite theorem; possibly a general structural lemma | Medium (finite); low (general proof) | Review of the D ≤ 4 chain; human proof for the strictly slack case; cat₁₁–cat₁₅; literature check (arXiv:2611.36230) |
| A2c | H2: D(g ⊕ g') = D(g)+2 (exact KRW for outer XOR₂) | Opened in session 2: Lemma S for XOR (every input is an anchor); counting never decides; holds for all g on ≤ 3 variables (one case uncertified); m = 4 with D(g) ≤ 3 running | as A2 | Second exact KRW case; tests whether H1-type structure extends | Medium (finite); low (general) | Certify EXACT1₃; stronger constraints for D(g) = 4 classes on 4 variables |
| A3 | Formula-size multiplicativity L(f∘g) vs L(f)L(g) | Exact small cases | as A2 | Relates to Andreev-type n³ bounds | Medium | Build exact formula-size SAT tool |
| A4 | Algorithms ⇒ lower bounds (Williams program) | Faster-than-brute-force SAT/CAPP algorithms for circuit classes | Non-natural (uses diagonalisation + algorithms); proven to work for ACC⁰ | Could extend NEXP/NQP lower bounds | Low in this environment | Literature study; identify a small class where a new algorithm is plausible |
| A5 | Proof complexity | Lower bounds for stronger proof systems on small instances (exact minimum refutation sizes) | Super-polynomial bounds for all proof systems ⇒ NP ≠ coNP ⇒ P ≠ NP; current frontier far from that | Data, possible conjectures | Medium for data | Exact shortest-resolution experiments on PHP / Tseitin |
| A6 | P = NP direction: candidate algorithm falsification | For any proposed polynomial-time SAT method: proof obligations + adversarial instance search | Must be compatible with extension-complexity, resolution and other unconditional lower bounds on *specific* algorithm families | Would be a resolution | Very low (no candidate algorithm currently survives standard checks) | Maintain falsification protocol; test any candidate against PHP/Tseitin/random 3-SAT and extension-complexity |
| A7 | Hardness magnification / MCSP | Small-scale MCSP experiments | Locality barrier (Chen et al. 2020) | Conceptual | Low | Literature study only for now |
| A8 | Algebraic / GCT | — | Occurrence obstructions ruled out (BIP 2019) | — | Very low here | Not scheduled |

## Prioritisation rationale (session 1)

1. **A1 and A2 first**: they are executable now, yield checkable outputs, and
   build reusable verified infrastructure (exact synthesis + independent
   proof checking).
2. **A3/A5 next**: same infrastructure, different measure.
3. **A4/A6/A7/A8**: literature-level until a concrete, testable sub-question
   appears.

## What would change the plan

* A defect pattern in A2 that is *not* explained by rounding of
  `⌈log₂ L⌉`-type effects ⇒ invest in a structural explanation/proof.
* A family where exact data contradicts a stated conjecture in the literature
  ⇒ verify with certificates, then document and do a novelty check.
* Repeated timeouts at small sizes ⇒ improve encodings (symmetry breaking,
  KW-game encodings) before scaling.
