# Agent roles

Independent agents are used where independence adds value (adversarial review,
literature fetching). AI agreement is **not** treated as verification: an
agent's report is input that must be checked, and its findings are recorded
with the action taken.

| Role | Session 1 use | Output |
|---|---|---|
| Research (main session) | Tools, experiments, Lemma 1, documentation | This repository |
| Adversarial reviewer | Fresh-context agent instructed to break the soundness arguments of every tool and claim (encodings, prunings, proof checker, Lemma 1, reductions, overstatements) | `agents/review_session1_adversarial.md` + responses in `agents/review_session1_responses.md` |
| Literature fetcher | Attempted to read arXiv 2611.36230; failed (arxiv.org blocked) — recorded as unread | `literature/LITERATURE_DB.md` (entry marked unverified) |
| Computational / formal verification | Performed in the main session with independent code paths (brute force, closure programs, DRUP checker) rather than by agents | `tools/`, `formal_verification/README.md` |

Guidelines for future sessions:
* Give agents independent tasks; do not ask "do you agree?".
* Require concrete counterexamples or precise locations for any claimed flaw.
* Record every agent finding and the response (fixed / rebutted with reason /
  open) — never silently drop one.
