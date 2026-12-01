# Research Log

## Session 1 — 2026-12-01

**Start state.** Repository `Carknee/Claude-Autonomous-P-vs-NP-Problem-Research`
(public) contained only `README.md` (initial commit `fdd24c1`). Working branch
`claude/p-vs-np-research-nb4u5g`. Nothing to preserve beyond the README
tagline (kept verbatim in the new README).

**Environment.** 4 cores, 15 GB RAM. Installed python-sat, z3-solver, sympy,
scipy, networkx. Lean install refused by permission policy (see blockers).
arXiv / Semantic Scholar APIs blocked; web search available.

**Literature checks (web search, this session).** KRW status (open; known for
inner XOR — Håstad; inner universal relation — EIRS/HW, GMWW; strong
composition — Meir FOCS 2023; Chukhin–Kulikov–Mihajlin STACS 2025);
Li–Yang 3.1n bound; Schnorr 3(n−1) for XOR over U₂; partial n=4 B₂ cost
distribution (Soeken et al. 2017). No prior SAT-based exact-depth KRW
experiments found in a quick search (this is **not** a novelty claim).

**Cycle 1 — infrastructure.** Built and validated:
circuit_sat (SAT), brute_circuits (exhaustive), formula_sat (SAT+CEGAR),
depth_closure/size_closure (exhaustive), drup_check (proof checker).
Cross-validation: 0 mismatches (details in RESEARCH_STATE §4).

**Cycle 2 — KRW sweep.** k=2,m=2: all defects 0. k=2,m=3: first 38/40 done,
all defects 0; two compositions with XOR outer and depth-4 inner pending.

**Cycle 3 — depth/size slack.** Computed `D − ⌈log₂ L⌉` for all NPN classes
n ≤ 4: values in {0,1}; 1 slack class at n=3, 34 at n=4. Proved Lemma 1
(size additivity), reducing H1 to slack classes.
