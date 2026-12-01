"""
H1 for the k = 8 part of the D(g) <= 4 programme (approaches/A2b,
"Observation (finiteness for bounded depth)"):

  functions g with 8 essential variables, D(g) = 4 and L_{<=4}(g) <= 8.

Such g has a depth-4 formula with <= 8 leaves; with 8 essential variables it
has exactly 8 leaves and reads each variable once, so g is READ-ONCE with
read-once depth <= 4.  Conversely D(g) <= 3 would need a formula with <= 8
leaves, again read-once, so D(g) = 4 iff the read-once depth is exactly 4.
Read-once functions up to NPN equivalence = unlabeled alternating AND/OR
trees (fan-in >= 2, leaves = distinct positive variables) with the root type
fixed (output negation = dual tree; both H1 forms are tested).  The read-once
depth of a tree is computed by the Kraft rule: a node whose children have
optimal depths d_1..d_k has optimal depth min{D : sum 2^{d_i} <= 2^D}.
(Uniqueness of read-once formulas is classical; independently of it, the
script certifies D(g) >= 4 by a DRUP-checked depth-3 UNSAT for every class.)

L_{<=4}(g) = 8 = 2^{D-1}: g is depth-tight, so Lemma T' applies; ell = 8 is
trivial (8 essential variables).  Each instance is refuted twice:
  * Lemma T' structured CNF (h1_structured.structured_cnf), DRUP-certified;
  * Lemma S survival CNF (h1_survival.survival_cnf, ell = 8), solver only
    (a check independent of Lemma T').

Usage: python3 h1_readonce8.py
Output: results/h1_readonce8.json
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
sys.path.insert(0, HERE)
from certify import certify_unsat  # noqa: E402
from formula_sat import depth_at_most, depth_cnf  # noqa: E402
import h1_structured as HT  # noqa: E402
import h1_survival as HS  # noqa: E402

K = 8


def partitions(n, maxpart=None):
    """Integer partitions of n into parts >= 1, non-increasing."""
    if maxpart is None:
        maxpart = n
    if n == 0:
        yield []
        return
    for p in range(min(n, maxpart), 0, -1):
        for rest in partitions(n - p, p):
            yield [p] + rest


_trees = {}


def trees(n):
    """Unlabeled alternating trees with n leaves whose root has the 'current'
    op (the op is implicit: children of a node have the other op).  A tree is
    'L' (leaf, n = 1) or a sorted tuple of >= 2 child trees."""
    if n in _trees:
        return _trees[n]
    res = set()
    if n == 1:
        res.add("L")
    else:
        for parts in partitions(n):
            if len(parts) < 2:
                continue
            # multiset of children: choose a tree for each part, canonical by sorting
            def rec(i, acc):
                if i == len(parts):
                    yield tuple(sorted(acc, key=repr))
                    return
                for t in trees(parts[i]):
                    yield from rec(i + 1, acc + [t])
            for ch in rec(0, []):
                res.add(ch)
    _trees[n] = sorted(res, key=repr)
    return _trees[n]


def ro_depth(t):
    if t == "L":
        return 0
    ds = [ro_depth(c) for c in t]
    D = 0
    while sum(2 ** d for d in ds) > 2 ** D:   # Kraft: binary arrangement of depth D exists
        D += 1
    return D


def truth_table(t, root_and=True):
    nvar = [0]

    def ev(t, is_and):
        if t == "L":
            i = nvar[0]
            nvar[0] += 1
            return sum(1 << x for x in range(1 << K) if (x >> i) & 1)
        vals = [ev(c, not is_and) for c in t]
        r = vals[0]
        for v in vals[1:]:
            r = (r & v) if is_and else (r | v)
        return r
    tt = ev(t, root_and)
    assert nvar[0] == K
    return tt


def main():
    T = [t for t in trees(K) if ro_depth(t) == 4]
    print("alternating trees with 8 leaves: %d; read-once depth exactly 4: %d" % (len(trees(K)), len(T)), flush=True)
    path = os.path.join(HERE, "results", "h1_readonce8.json")
    done = {r["tree"]: r for r in json.load(open(path))} if os.path.exists(path) else {}
    for t in T:
        key = repr(t)
        if key in done:
            continue
        g = truth_table(t)
        rec = {"tree": key, "g_tt_hex": "%064x" % g}
        t0 = time.time()
        res, _, pts, _ = depth_at_most(g, K, 3)
        assert res is False, "read-once depth 4 but a depth-3 formula exists?"
        ok, msg, _ = certify_unsat(depth_cnf(g, K, 3, pts)[0], "ro8_D", "cadical195")
        rec["D_lower_bound_certificate"] = {"verified": ok, "checker": msg.splitlines()[0]}
        for form in ("AND", "OR"):
            r1, p1, cnf = HT.run_structured(g, K, 4, form, 3600)
            entry = {"structured": {False: "UNSAT", True: "SAT -- H1 FAILS", None: "timeout"}[r1],
                     "points": len(p1)}
            if r1 is False:
                ok3, msg3, plen = certify_unsat(cnf, "ro8_S", "cadical195")
                entry["structured_certificate"] = {"verified": ok3, "checker": msg3.splitlines()[0]}
            r2, p2, _ = HS.run(g, K, 4, 8, form, 3600)
            entry["survival_LemmaS"] = {False: "UNSAT", True: "SAT -- H1 FAILS", None: "timeout"}[r2]
            rec[form] = entry
        rec["seconds"] = round(time.time() - t0, 1)
        print(json.dumps({k: rec[k] for k in ("tree", "AND", "OR", "seconds")}), flush=True)
        done[key] = rec
        with open(path, "w") as fh:
            json.dump([done[k] for k in sorted(done)], fh, indent=1)


if __name__ == "__main__":
    main()
