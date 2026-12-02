"""
Partial-function versions of H1 -- does H1 survive when g is only a promise
problem?  (A proof of H1 by induction over sub-protocols of the KW game would
naturally pass through partial functions: after a few rounds Alice and Bob
hold sub-rectangles, not full preimages.)

A partial function is a pair (S, Z) of disjoint non-empty sets of inputs in
{0,1}^m; D(S, Z) = least depth of a De Morgan formula that is 1 on S and 0 on
Z (= KW communication complexity of the promise relation).  For the AND of
two copies, Alice holds (x, y) in S x S and Bob holds a pair with a 0 in at
least one copy.  Two variants of Bob's other copy:
  * "full"  (strongest promise; the formula must be 0 on
             (Z x (S u Z)) u ((S u Z) x Z))
  * "semi"  (other copy unrestricted; 0 on (Z x U) u (U x Z), U = {0,1}^m)
Partial-H1 (variant v):  D(G_v) = D(S, Z) + 1.  ("semi" is implied by "full".)
The OR form of (S, Z) is the AND form of (Z, S) after output negation, so it
suffices to test the AND form over ordered pairs (S, Z).

All depth questions are exact SAT questions on the specified points only
(formula_sat.depth_cnf with the point set = domain; no CEGAR needed).

Usage: python3 partial_h1.py exhaustive M          (all NP classes, M <= 3)
       python3 partial_h1.py sample M COUNT SEED [DMAX [DENSITY]]   (random partial functions)
Output: results/partial_h1_<mode>_m<M>.json
"""
import itertools
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from formula_sat import depth_cnf, decode_tree, eval_tree  # noqa: E402
from pysat.solvers import Solver  # noqa: E402


def depth_ok(ones, zeros, n, d):
    """Is there a depth-<=d formula on n variables that is 1 on `ones`, 0 on `zeros`?"""
    f = 0
    for t in ones:
        f |= 1 << t
    pts = sorted(set(ones) | set(zeros))
    cnf, pool = depth_cnf(f, n, d, pts, lex_sb=True)
    with Solver(name="cadical195", bootstrap_with=cnf) as s:
        if not s.solve():
            return False, None
        tree = decode_tree(s.get_model(), pool, n, d)
    val = eval_tree(tree, n, d)
    assert all((val >> t) & 1 for t in ones) and not any((val >> t) & 1 for t in zeros)
    return True, tree


def partial_depth(S, Z, m):
    d = 0
    while not depth_ok(S, Z, m, d)[0]:
        d += 1
    return d


def composed(S, Z, m, variant):
    U = range(1 << m)
    dom = sorted(set(S) | set(Z))
    other = dom if variant == "full" else U
    ones = [x | (y << m) for x in S for y in S]
    zeros = set()
    for z in Z:
        for o in other:
            zeros.add(z | (o << m))
            zeros.add(o | (z << m))
    return ones, sorted(zeros)


def transforms(m):
    out = []
    for perm in itertools.permutations(range(m)):
        for neg in range(1 << m):
            out.append((perm, neg))
    return out


def apply(t, perm, neg, m):
    t ^= neg
    r = 0
    for i in range(m):
        if (t >> i) & 1:
            r |= 1 << perm[i]
    return r


def canon(S, Z, m, T):
    best = None
    for perm, neg in T:
        key = (tuple(sorted(apply(t, perm, neg, m) for t in S)), tuple(sorted(apply(t, perm, neg, m) for t in Z)))
        if best is None or key < best:
            best = key
    return best


def test_pair(S, Z, m):
    d = partial_depth(S, Z, m)
    rec = {"S": list(S), "Z": list(Z), "D": d}
    for variant in ("full", "semi"):
        ones, zeros = composed(S, Z, m, variant)
        ok, tree = depth_ok(ones, zeros, 2 * m, d)
        rec[variant] = "FAILS (depth-%d formula exists)" % d if ok else "holds"
        if ok:
            rec[variant + "_formula"] = repr(tree)
    return rec


def main():
    mode, m = sys.argv[1], int(sys.argv[2])
    out_path = os.path.join(HERE, "results", "partial_h1_%s_m%d.json" % (mode, m))
    t0 = time.time()
    recs = []
    if mode == "exhaustive":
        T = transforms(m)
        seen = set()
        for assign in itertools.product((0, 1, 2), repeat=1 << m):     # 2 = undefined
            S = tuple(t for t in range(1 << m) if assign[t] == 1)
            Z = tuple(t for t in range(1 << m) if assign[t] == 0)
            if not S or not Z:
                continue
            c = canon(S, Z, m, T)
            if c in seen:
                continue
            seen.add(c)
            recs.append(test_pair(c[0], c[1], m))
    else:
        count, seed = int(sys.argv[3]), int(sys.argv[4])
        dmax = int(sys.argv[5]) if len(sys.argv) > 5 else 99      # skip pairs with D(S, Z) > dmax
        dens = float(sys.argv[6]) if len(sys.argv) > 6 else 2 / 3  # probability that a point is defined
        rng = random.Random(seed)
        skipped = 0
        while len(recs) < count:
            assign = [(rng.random() < 0.5) if rng.random() < dens else 2 for _ in range(1 << m)]
            S = tuple(t for t in range(1 << m) if assign[t] is True)
            Z = tuple(t for t in range(1 << m) if assign[t] is False)
            if not S or not Z:
                continue
            if partial_depth(S, Z, m) > dmax:
                skipped += 1
                continue
            recs.append(test_pair(S, Z, m))
        print("skipped (D > %d): %d" % (dmax, skipped), flush=True)
    fails = {v: sum(1 for r in recs if r[v] != "holds") for v in ("full", "semi")}
    summary = {"mode": mode, "m": m, "pairs": len(recs), "fails": fails,
               "by_depth": {str(d): sum(1 for r in recs if r["D"] == d) for d in sorted(set(r["D"] for r in recs))},
               "seconds": round(time.time() - t0, 1)}
    print(json.dumps(summary), flush=True)
    for r in recs:
        if r["full"] != "holds" or r["semi"] != "holds":
            print(json.dumps(r), flush=True)
    with open(out_path, "w") as fh:
        json.dump({"summary": summary, "records": recs}, fh, indent=0)


if __name__ == "__main__":
    main()
