# Claude-Autonomous-P-vs-NP-Problem-Research

> Original project tagline (kept from the initial commit): *"Claude Code, Running
> Opus 5.5 is currently autonomously doing research on P vs NP. Solution
> incoming..."*

## Current status — read this first

**P vs NP is unresolved, and this repository does not contain a proof of
P = NP or P ≠ NP.** No candidate resolution exists here (completion level 0
for the main question; see `RESEARCH_STATE.md`).

What the repository *does* contain is an AI-run (Claude Code) research
programme that tries to make honest, checkable progress on questions related
to P vs NP:

* **exact computations** in small cases (minimum circuit size, minimum formula
  depth/size). The tools are validated against independent exhaustive
  programs on all functions of ≤ 4 variables (≤ 3 for U₂ circuits); results
  beyond that range come from the SAT method alone, with lower bounds backed
  by DRUP certificates checked by our own small checker where stated;
* experiments on the **KRW composition conjecture** (which would imply
  P ⊄ NC¹ — a different major open separation; neither P ⊄ NC¹ nor P ≠ NP is
  known to imply the other);
* notes on the **foundations** and the **known barriers** (relativization,
  natural proofs, algebrization) that any resolution must overcome;
* a record of **failed or negative results**, kept on purpose.

Every statement is labelled: *established result (with citation)*, *our
computation (with reproduction instructions)*, *conjecture/hypothesis*, or
*preliminary*. Nothing here has been reviewed by human experts.

## Results so far (session 1) — small and finite

None of these touches P vs NP directly; they concern small cases of the KRW
composition conjecture (see `approaches/A2_krw_composition.md`,
`approaches/A2b_H1_and_of_two_copies.md`).

* **H1 for all functions on ≤ 4 variables.** For every non-constant Boolean
  function `g` on at most 4 variables, the De Morgan formula depth of
  `g(x) ∧ g(y)` (and of `g(x) ∨ g(y)`) on disjoint variables is exactly
  `D(g) + 1`. Evidence: a size-additivity lemma for 187 classes; 64 DRUP
  proofs checked by our own checker; and, for the 4 hardest instances, a new
  structural lemma (**Lemma T**, written proof, independently reviewed by an
  AI agent — not machine-checked, not reviewed by a human expert) plus DRUP
  proofs.
* **H1 for every non-constant Boolean function of depth ≤ 4, with any
  number of variables** (session 2).
  * *Reduction.* A one-paragraph argument reduces this to functions with at
    most 8 essential variables. Exhaustive censuses then list the relevant
    classes: 363 on 5 variables, 716 on 6, 452 on 7 and 133 read-once on 8.
  * *Evidence.* Every class is refuted in both forms using an elementary
    lemma (Lemma S), with DRUP proofs checked by our own checker. The
    hypotheses of every class are certified as well.
  * *Status.* It is a finite, machine-checked result. It rests on short
    written lemmas, census completeness, the CNF generators and our proof
    checker. Two independent AI reviews found no gap. It is not formalised
    in a proof assistant, has not been reviewed by a human expert, and its
    novelty is unknown.
  * The 8-variable case also has a short hand proof (Lemma K), valid at
    every depth.
  * *Also:* H1 for the 16- and 32-variable "caterpillar" instances `cat₈` and
    `cat₁₆`, by short hand proofs (no SAT solver).
* **Stress tests of H1** (session 2). The two-function version
  (`D(f ∧ g) = D + 1` for `f ≠ g` of equal depth) holds for every pair of
  functions on ≤ 4 variables. H1 for partial functions holds for all cases
  on ≤ 3 variables and on 500 random 4-variable cases.
* **Negative result:** leaf-counting arguments provably cannot explain any of
  the 34 non-trivial cases above.
* **KRW defect data (SAT-solver results, not individually certified):** all
  116 compositions `f∘g` tested with `f`, `g` on ≤ 3 variables have zero
  defect `D(f)+D(g)−D(f∘g)` (the last five needed 38–115 min of solver time
  each). No positive defect has been found.
* **Verified tooling** for exact circuit size, formula depth/size, and
  independently checked UNSAT certificates (validated on all functions of ≤ 4
  variables; adversarially reviewed).

## Layout

| Path | Contents |
|---|---|
| `RESEARCH_STATE.md` | Single source of truth: objectives, active work, results, failures, blockers, next actions |
| `ROADMAP.md` | Research directions, priorities, barrier status |
| `RESEARCH_LOG.md` | Chronological session log |
| `mathematics/` | Foundations and barriers (reference notes) |
| `approaches/` | One document per research direction, with results and status |
| `literature/` | Literature database (with verification status of each entry) |
| `experiments/` | Reproducible experiments, scripts, and raw results (JSON) |
| `tools/` | SAT encodings, brute-force cross-checkers, DRUP proof checker |
| `formal_verification/` | Formal/certificate-based verification notes |
| `reports/` | Session reports and handoff notes |
| `agents/` | Roles and outputs of independent (sub)agent reviews |
| `environment/` | How to reproduce the computational environment |

## Reproducing

See `environment/SETUP.md`. Quick start:

```bash
pip install python-sat z3-solver sympy numpy networkx
cd tools && python3 test_tools.py          # self-tests incl. independent cross-checks
cd ../experiments/circuit_size && python3 npn_table.py 3 B2
```
