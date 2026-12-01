# Adversarial review: `tools/drup_check/drup_check.cpp` version 2 (deletions applied)

Reviewer: independent adversarial reviewer (session 2), 2026-12-01.
Target: `tools/drup_check/drup_check.cpp` at commit `e15d42f` (byte-identical to the
file reviewed), diffed against version 1 (`drup_check_v1.cpp`, deletions ignored).
No repository file was modified; all scratch files are in
`/tmp/claude-0/-home-user-Claude-Autonomous-P-vs-NP-Problem-Research/a90cbd0c-7bd0-56b2-b7c2-3ae85779010c/scratchpad/review3/`.

## Verdict

**I found no way to make version 2 print VERIFIED on a satisfiable CNF, and no
CNF/proof pair that v2 verifies but v1 does not.** The soundness argument in the
header is correct; a few sentences in it are worded loosely (see m1, m2). The claim
"v2 VERIFIED implies v1 VERIFIED" is **true for this implementation**, but the
reason given in the README ("v2's database is always a subset of v1's") is not
enough on its own. It also needs the fact that `propagate()` computes the full
unit-propagation fixpoint, which I checked by reading the code and by testing
(m3).

- **Serious findings: none.**
- **Moderate findings: none.**
- **Minor findings: 8** (m1 to m8 below). Three are documentation wording. Two
  are resource or denial-of-service issues new in v2. Three were already present
  in v1. None of them can produce a false VERIFIED.

## Why v2 is sound (my own check of the argument)

1. *Every clause ever stored is implied by F.* A clause is stored only by
   `add_clause`, which is called for CNF clauses and, in the proof loop, only
   after `rup(c)` succeeded. `rup` propagates over stored, non-deleted clauses
   plus the top-level trail. By induction both are implied by F. Deleted
   clauses are skipped (`if (deleted[cid]) continue;` comes before any use of
   the clause), and they would be implied by F even if they were used.
2. *Every top-level literal is implied by F.* Literals reach the trail at top
   level only through `add_clause` (the single non-false literal of an implied
   clause) or through `propagate` over implied clauses. `rup` always calls
   `backtrack(sz)`, including on the early-return path. Throughout the proof
   loop, `qhead == trail.size()` holds when `rup` is entered, because every
   top-level `propagate` either reaches the fixpoint or sets `top_conflict`.
   So the temporary assignments never leak to top level, and no pending
   top-level work is skipped.
3. *`top_conflict` means F is UNSAT.* It is set only when an implied clause is
   empty or false under implied top-level literals, or when propagation of
   implied clauses conflicts at top level.
4. *Deletion matching.* `delete_clause` looks up the bucket by `key_of`. It then
   compares the exact sorted, duplicate-free literal sets and marks one live
   match as deleted (multiset semantics: one copy per deletion line). So a hash
   collision can cost time but can never delete the wrong clause. Clauses are
   reordered in place by `add_clause` and `propagate`, but only by swaps, so
   their literal set never changes and `sorted_set` gives the same result at
   store time and at delete time. Some clauses are never stored: units, which
   live only on the trail; tautologies; empty or false clauses, which set
   `top_conflict`; and clauses added after `top_conflict`. Deleting any of these
   matches nothing and is a no-op. "d 0" and "d -0" are harmless no-ops. A 'd'
   at end of file, "d d", 'd' in the middle of a clause, "d1" and "D" are all
   parse errors.
5. *Deleting a reason clause.* A deleted clause can be the reason for a
   top-level literal. The literal stays assigned, which is sound by point 2.
   This also costs no propagation strength: a reason clause is satisfied at top
   level, so it can never again become unit or false. Deleting it is therefore
   equivalent to drat-trim's policy of ignoring such deletions.
6. *Lazy removal of deleted clauses from watch lists.* A deleted id is dropped
   from the watch list being scanned. This also happens on the `conflict` path,
   where the remaining live watchers are copied. A deleted clause's other
   watch-list entry is dropped when that list is next scanned. `deleted.size()
   == clauses.size()` always holds, because `store()` runs immediately after
   every `clauses.push_back`. A clause id is never reused, so a re-added clause
   gets a fresh id and the stale entry of the old id is harmless.
   `watches[li(c[1])].push_back` never targets the list being scanned, because
   the new watch is non-false and `falselit` is false.

## Why v2 VERIFIED implies v1 VERIFIED

Let D1 ⊇ D2 be the stored clauses and T1 ⊇ T2 the top-level assignments of v1
and v2 at the same proof position, while v1 is still running. Suppose both
propagations are *complete*, meaning they reach the full unit-propagation
fixpoint. Then unit propagation is monotone in both the clauses and the
assignment, so whenever `rup` succeeds in v2 it also succeeds in v1. In
`add_clause`, v1 has at most as many non-false literals as v2. Either v1 hits
`top_conflict` (it stops and prints VERIFIED), or v1 stores the same clause and
derives a superset of v2's new literals. The invariant is therefore maintained.
v2 can never reach `top_conflict` before v1. Both share the parser, so v2 cannot
read a token v1 did not read before v1 stops.

Completeness holds because the two-watched-literal invariant is maintained: if
a watched literal is false at top level, the other watched literal is true at
top level. At add time the watches are either two non-false literals, or the
single non-false literal (immediately assigned true) plus a false one.
Temporary propagation inside `rup` moves watches only to literals that are
non-false under a superset of T. After a temporary unit or conflict, both
watches are unassigned or true at top level. (If the other watch were false at
top level, the invariant before the move would already have required the
temporary-false watch to be true at top level, which is a contradiction.) The
differential test below confirms this: v1 and v2 agreed *exactly* with a naive
complete-unit-propagation reference model, down to the index of the failing
lemma, in 21,528 cases.

## Findings

### Minor

**m1 (documentation): "deletions of unit clauses are ignored" is imprecise.**
Length-1 clauses are never stored, so deleting them is a no-op. However,
deleting a multi-literal clause that is currently unit under the top-level
assignment (a reason clause) **is applied**; only the literal it implied stays
assigned. This is sound and costs no strength (point 5). Suggested wording:
"deletions of length-1 clauses match nothing; deleting a reason clause keeps the
literal it implied".
Reproduction (both versions VERIFIED; v2 reports "1 of 1 deletions applied"):
`p cnf 5 6 / 1 0 / -1 2 0 / -2 3 4 0 / -2 3 -4 0 / -3 5 0 / -3 -5 0` with proof
`d -1 2 0 / 3 0 / 0`. Unit deletion is a no-op: `unitdel.cnf` with proof
`d 1 0 / 2 0 / 0` is VERIFIED by both versions, and v2 reports "0 of 1
deletions applied".

**m2 (documentation): header bullet 3, "VERIFIED is printed only if unit
propagation on D alone ... reaches a conflict".** In v2 the final conflict may
also use top-level literals whose reason clauses have since been deleted (see
bullet 2 of the header). The conclusion is unaffected. Suggested wording: "on D
together with the retained top-level literals, all of which are implied by F".

**m3 (documentation): the README justification for "v2 accepts ⇒ v1 accepts" is
incomplete.** `formal_verification/README.md` says this follows because "v2's
database is always a subset of v1's". A subset database alone does not imply it
for a checker whose propagation could depend on history. The argument also
needs (a) the top-level assignment of v2 to be a subset of v1's, and (b)
complete propagation in both versions. Both hold here (section above). The
conclusion is true; only the stated reason is short. Note also that v2's
soundness does not depend on this claim at all.

**m4 (resource, new in v2): memory is never released, and v2 can be slower and
larger than v1.** Deleted clauses keep their literal vectors. Their `by_key` map
nodes and emptied vectors stay. Their ids stay in the watch lists of literals
that are never falsified. The `by_key` index adds about 80 bytes per stored
clause. Measured with `mem.py weaken 600000` (300k random 3-clauses; 600k
weakening lemmas, each deleted right after it is added): v1 took 2.89 s and
89 MB maxRSS, v2 took 4.48 s and 163 MB. On a real proof v2 was much faster:
th(4,2) circuit CNF at s=6, cadical proof of 474,316 lines with 238,365
deletions, v1 105.7 s and v2 20.2 s. So "≈3× faster" depends on the workload,
and peak memory is *higher* than v1's, not lower. Consider whether this matters
for the 643 MB certificate. A fix, if wanted: erase empty `by_key` entries and
`clauses[cid].clear()` + `shrink_to_fit()` on deletion.

**m5 (denial of service, new in v2): quadratic deletion of many identical
copies.** `ids.erase(ids.begin()+k)` with k = 0 (the oldest live copy) costs
O(multiplicity) per deletion. With `mem.py dups K` (K copies of `1 2 3`, then K
deletions): K = 50k gave v1 0.08 s and v2 0.21 s; K = 100k gave v1 0.16 s and
v2 0.74 s, roughly quadratic. Solver proofs do not do this; only a hostile proof
file could. It is a timeout, never a wrong answer.

**m6 (robustness, new in v2): `key_of` is a weak hash.** It is FNV-1 applied to
whole 32-bit words, and exact 64-bit collisions are easy to build. A birthday
search over 3-literal sets (`collide.py`) found the colliding pair
`{-2478,-2450,524288}` / `{-2477,-2448,720087}` (key `0x3361c029cd353755`) in
seconds. Correctness is unaffected: `col_test.py` runs four cases (delete the
absent colliding clause, delete one of two colliding clauses in either order,
delete repeatedly), and v2 always deletes the right clause; the ASan build
agrees. A build with every key forced to collide (`v2collide`,
`key_of = s.size() % 2`) gave the same result as v2 in all 3,206 randomized
cases in which it was run. Building large multi-collision buckets was not easy:
the largest group found by `multicollide.py` had 6 sets. So the risk is a
theoretical slowdown only. Natural clauses did not collide at all: zero
collisions among all 2.2M non-tautological 3-sets over 120 variables, and in the
other small families tried (`collide_rate.py`).

**m7 (already in v1): unbounded variable indices and signed overflow.** Proof
literals are not bounded by the header (extension variables are allowed). Up to
|lit| < 2^30 is accepted, and `ensure_var` resizes `watches` to 2·|lit|+2
vectors: about 48 GB for |lit| ≈ 2^30. Under `ulimit -v 3000000` this ended in
`std::bad_alloc` (exit 134). For |lit| = 2^30−1, either in the proof or as the
CNF header `p cnf 1073741823 0`, the expression `2 * nvars + 2` overflows `int`.
UBSan reports "signed integer overflow: 1073741824 * 2" at line 89. The plain
build throws `length_error` (exit 134). It is never VERIFIED, but it is
undefined behaviour and could OOM the shared machine. Suggested fix: reject
|lit| ≥ 2^28 (or some sane cap) in `parse_int`'s callers, and compute sizes in
`size_t`.

**m8 (already in v1, cosmetic):**
- Once `top_conflict` is reached, the rest of the proof is not parsed. Garbage,
  or a trailing lone `d`, after the refuting step is accepted. Handcrafted case
  "garbage-after-empty-clause" is VERIFIED by both versions. This is sound,
  because the refutation is complete at that point.
- The first token of the `p` line is not checked to be exactly `p`:
  `pfoo cnf 2 4 ...` is accepted (`pfoo.cnf`).

## What I ran (all with `nice`, one process at a time)

- **Builds**: `g++ -O2 -Wall -Wextra` for v1 and v2 (no warnings). Also v2 with
  `-fsanitize=address,undefined` (`v2asan`), with `-fsanitize=undefined` only
  (`v2ubsan`), with `-D_GLIBCXX_ASSERTIONS` (bounds-checked `operator[]`,
  `v2dbg`), and the forced-collision variant `v2collide`.
- **Handcrafted cases** (`hand.py`, 37 cases; plus `cpath*.drup`, `unitdel`,
  `deof*`, `pfoo`, `col_test.py`): duplicate add/delete (multiset), duplicates
  in the CNF, lemmas with duplicate literals, deletions with permuted or
  duplicated literals, tautology lemma or deletion, unit deletion, `d 0`,
  `d -0`, `d` at EOF, `d d`, `1 d 2 0`, `d1`, `D`, deletion of a reason clause
  followed by a lemma that needs its literal, deleting every clause, delete then
  re-add, deletion of a clause satisfied at top level, extension variables in
  lemmas and deletions, deletion spanning lines, and a targeted conflict-path
  case. In `cpath`, the watch list of `-1` is [deleted, conflicting, live]; the
  live clause is still used later (VERIFIED), and the same proof with that
  clause deleted is rejected. Satisfiable CNFs were run with
  deletion-then-empty-clause proofs, bogus lemmas, empty proofs and re-adds.
  Every result was as expected. No satisfiable CNF was verified. No case had v2
  VERIFIED and v1 not. ASan, UBSan and assertion builds agreed with v2.
- **Randomized differential test** (`diff_test.py`, `ref.py`; seeds 1 to 4 for
  20 + 25 + 150 + 150 s): **21,528 CNF/proof checks** on random CNFs with 4 to
  24 variables. The CNFs include units, duplicate clauses, duplicate literals
  and tautologies. From seed 2 on, 95% of CNFs already refuted by unit propagation were
  skipped.
  Of the checks, **14,940 were on satisfiable CNFs**.
  - Proofs came from cadical195, cadical153, glucose4 and lingeling (pysat).
  - For satisfiable CNFs, the forged proofs were (a) the solver's proof for an
    UNSAT superset F + X, and (b) X prepended as "lemmas" to that proof.
  - Each base proof also got 8 random mutations, each combining 1 to 3 of:
    dropped lemmas, inserted bogus lemmas (sometimes with fresh variables),
    inserted deletions of original clauses or lemmas, swapped lines, an early
    `0`, permuted or duplicated literals, duplicated lines, a lemma turned into
    a deletion, deletions stripped, delete-then-re-add, shuffled windows, and
    deletion of all original clauses.
  - Every check compared v1 and v2 against a naive Python reference. The
    reference has complete unit propagation, keeps the top-level assignment as
    it accumulates, and deletes by multiset literal-set matching (`ref.py`).
    Each binary had to match the reference *exactly*: VERIFIED, failing lemma
    index, or end-of-proof failure. v2collide ran on a random 15% of checks
    (3,206) and v2asan on 5% (1,055).
  - **Result: 0 problems.** No VERIFIED on a satisfiable CNF. No case had v2
    VERIFIED and v1 not. v1 and v2 matched the reference in every check.
    v2collide and v2asan matched v2. In 338 checks (counted for seeds 2 to 4
    only) v1 verified and v2 did not, so the deletions really were applied and
    mattered.
- **Structured instances** (`struct_test.py`, 127 s): **840 checks**.
  - Instances: the project's own circuit CNFs (`circuit_sat.build_cnf` for
    MAJ3, XOR3 and th(4,2) at several s, both SAT and UNSAT) and pigeonhole
    PHP(4,3), PHP(5,4), PHP(6,5) and PHP(5,5).
  - Proofs came from 5 solvers. For satisfiable instances, forged proofs were
    used.
  - Mutations: early deletions, immediate deletion of lemmas, dropped lemmas,
    deletions moved earlier, an early `0`, delete-then-re-add.
  - Checks: v2 accepts every genuine proof and its deletion-stripped version;
    v2 VERIFIED implies v1 VERIFIED; nothing is verified on a satisfiable
    instance; v2dbg agrees with v2 on a random 30% of cases.
  - **0 problems.**
- **Large real proof** (`bigreal.py`, `bigreal2.py`): the th(4,2), s=6 circuit
  CNF with a 474k-line cadical proof. v1, v2 and v2dbg all VERIFIED; times are
  in m4. A forgery that moves every 50th deletion 2000 lines earlier, keeping
  the lemma sequence identical, is rejected by v2 at lemma 1206. I did not run
  v1 on it. v1 ignores deletions and the lemma sequence is unchanged, so v1
  would be expected to accept it. This is the intended direction: v2 is
  stricter.
- **Project tests**: `test_tools.test_drup()` and
  `test_tools.test_drup_deletions()` pass (run with `TMPDIR` in the scratchpad).
- **Memory, DoS and collisions**: `mem.py`, `collide.py`, `collide_rate.py`,
  `multicollide.py`, `col_test.py`, and the `ulimit -v 3000000` runs with huge
  literals (results in m4 to m7).

Not done: no comparison against drat-trim (not installed). I did not try
building large multi-collision buckets for m6 (for example by a Joux-style
construction) beyond the size-6 group found.
