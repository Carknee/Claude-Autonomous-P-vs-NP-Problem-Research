# Environment setup

Session 1 ran in an Anthropic-hosted Claude Code cloud container
(Linux, 4 cores, ~15 GB RAM, Python 3.13, gcc/g++, Rust, Node 22).
Files in the container are ephemeral; **GitHub is the durable store**.

## Python dependencies

```bash
pip install python-sat z3-solver sympy numpy scipy networkx
```

Versions used in session 1: python-sat 1.9.dev25 (CaDiCaL 1.9.5 and Glucose 4
backends), z3-solver 4.x, numpy 2.5.3, sympy 1.14, networkx 3.7.

## C++ tools (compiled on demand)

```bash
g++ -O2 -o brute_circuits tools/brute_circuits.cpp
g++ -O2 -o depth_closure  tools/depth_closure.cpp
g++ -O2 -o size_closure   tools/size_closure.cpp
g++ -O2 -o drup_check     tools/drup_check/drup_check.cpp
```

`tools/certify.py` compiles `drup_check` automatically into the system temp dir.

## Known environment limitations (session 1)

* **Lean 4 / elan**: installing elan by downloading and executing its
  installer script was refused by the session's permission policy. Formal
  proofs in Lean are therefore not yet available. Substitute used: DRUP
  certificates checked by our own small checker. To enable Lean, the user can
  allow the install (see `RESEARCH_STATE.md` §Blockers).
* **Network**: `export.arxiv.org` and `api.semanticscholar.org` are blocked;
  web search works and was used for literature checks.
* No Coq/Isabelle/Sage/GAP preinstalled.

## Randomness

All randomised components (CEGAR initial point sets in
`tools/formula_sat.py`) use fixed seeds (`seed=0` default), so runs are
deterministic given the same solver versions.
