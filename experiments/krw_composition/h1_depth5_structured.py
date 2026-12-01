"""
H1 for the remaining D(g) = 5 instances, with the structural necessary
conditions from the proof of Lemma T added to the depth-5 CNF.

Instances (m = 4, n = 8, d = 5; L(g) = 16, so L(G) = 32 = 2^5 is TIGHT):
  g1 = 0001011001101001  AND form   (OR form already proved by Lemma T)
  g2 = 0001011011101001  AND and OR forms

Valid necessary conditions for a depth-5 formula phi computing G, where
G = g(x) AND g(y) with anchors S = g^{-1}(1)  (OR form: G = g(x) OR g(y),
S = g^{-1}(0), roles of AND/OR swapped) -- see the proof of Lemma T:
  (a) exactly 16 leaves read x-variables (and 16 read y-variables);
  (b) the root gate is AND (OR form: OR);
  (c) both root children contain x-leaves and y-leaves;
  (d) no absorption: for every gate p with children A, B where A contains an
      x-leaf and B contains no x-leaf, B evaluates to the identity element of p
      (1 for AND, 0 for OR) at every point (0, y*) with y* in S; and
      symmetrically (swap x and y, points (x*, 0), x* in S).
(b)-(d) use D(g) = 5 and L(G) = 2^5; (a) uses L(G) = 2^5 and L(g) = 16.
The 2|S| anchor points are always included in the point set.  UNSAT of the
constrained CNF on any point set still proves D(G) > 5; SAT answers are
verified on all 256 inputs (and would REFUTE H1 for g).

Usage: python3 h1_depth5_structured.py [TIMEOUT]
"""
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from boolfn import compose  # noqa: E402
from formula_sat import depth_cnf, decode_tree, eval_tree  # noqa: E402
from pysat.card import CardEnc, EncType  # noqa: E402
from pysat.solvers import Solver  # noqa: E402

AND2, OR2 = 0b1000, 0b1110
m, n, d = 4, 8, 5
CASES = [("g1", 0b0001011001101001, "AND"), ("g2", 0b0001011011101001, "AND"),
         ("g2", 0b0001011011101001, "OR")]


def anchors(g, form):
    c = 1 if form == "AND" else 0
    return [t for t in range(1 << m) if ((g >> t) & 1) == c]


def structured_cnf(F, pts, g, form, use_bd=True):
    cnf, pool = depth_cnf(F, n, d, pts, lex_sb=True)
    nint, nleaf = (1 << d) - 1, 1 << d
    HX = lambda v: pool.id(("HX", v))  # noqa: E731  subtree of v contains an x-leaf
    HY = lambda v: pool.id(("HY", v))  # noqa: E731  ... a y-leaf
    xl = list(range(2 * m))
    yl = list(range(2 * m, 4 * m))
    for u in range(nleaf, 2 * nleaf):
        for H, lits in ((HX, xl), (HY, yl)):
            sel = [pool.id(("L", u, l)) for l in lits]
            cnf.append([-H(u)] + sel)
            for s in sel:
                cnf.append([H(u), -s])
    for v in range(1, nint + 1):
        for H in (HX, HY):
            cnf += [[-H(v), H(2 * v), H(2 * v + 1)], [H(v), -H(2 * v)], [H(v), -H(2 * v + 1)]]
    # (a) exactly 16 x-leaves
    ind = [HX(u) for u in range(nleaf, 2 * nleaf)]
    card = CardEnc.equals(lits=ind, bound=nleaf // 2, top_id=pool.top, encoding=EncType.seqcounter)
    pool.occupy(pool.top + 1, card.nv)     # reserve the encoder's auxiliary variables (review s2 m2)
    pool.top = max(pool.top, card.nv)
    cnf.extend(card.clauses)
    A = lambda v: pool.id(("A", v))  # noqa: E731  True = AND
    S = anchors(g, form)
    ptset = set(pts)
    assert all((ys << m) in ptset and ys in ptset for ys in S), "anchor points must be in the point set"
    if use_bd:
        cnf.append([A(1)] if form == "AND" else [-A(1)])                       # (b)
        cnf += [[HX(2)], [HY(2)], [HX(3)], [HY(3)]]                             # (c)
    # (d) no absorption at anchor points
    Y = lambda v, t: pool.id(("Y", v, t))  # noqa: E731
    for v in range(1, nint + 1):
        for (a_, b_) in ((2 * v, 2 * v + 1), (2 * v + 1, 2 * v)):
            # a_ has an x-leaf, b_ has none (b_ is y-only): b_ = id(v) at (0, y*)
            for ys in S:
                t = ys << m
                yb = Y(b_, t)
                cnf.append([-HX(a_), HX(b_), -A(v), yb])     # AND: identity 1
                cnf.append([-HX(a_), HX(b_), A(v), -yb])     # OR: identity 0
            # a_ has a y-leaf, b_ has none (x-only): b_ = id(v) at (x*, 0)
            for xs in S:
                t = xs
                yb = Y(b_, t)
                cnf.append([-HY(a_), HY(b_), -A(v), yb])
                cnf.append([-HY(a_), HY(b_), A(v), -yb])
    return cnf, pool


def run(g, form, timeout, seed=0, use_bd=True):
    F = compose(AND2 if form == "AND" else OR2, 2, g, m)
    rng = random.Random(seed)
    allpts = list(range(1 << n))
    S = anchors(g, form)
    base = set([ys << m for ys in S] + [xs for xs in S])
    pts = set(base) | set(rng.sample(allpts, min(24, len(allpts))))
    t0 = time.time()
    while True:
        cnf, pool = structured_cnf(F, sorted(pts), g, form, use_bd)
        with Solver(name="cadical195", bootstrap_with=cnf) as s:
            ok = None
            while ok is None:
                if time.time() - t0 > timeout:
                    return None, len(pts), None
                s.conf_budget(20000)
                ok = s.solve_limited()
            if not ok:
                return False, len(pts), sorted(pts)
            tree = decode_tree(s.get_model(), pool, n, d)
        diff = eval_tree(tree, n, d) ^ F
        if diff == 0:
            return True, len(pts), tree
        pts.add(rng.choice([t for t in allpts if (diff >> t) & 1]))


def main():
    timeout = float(sys.argv[1]) if len(sys.argv) > 1 else 3600
    out = []
    for name, g, form in CASES:
        t0 = time.time()
        res, npts, extra = run(g, form, timeout)
        verdict = {False: "H1 holds (D(G) = 6)", True: "H1 FAILS (D(G) = 5)", None: "timeout"}[res]
        rec = {"g": name, "g_tt": format(g, "016b"), "form": form, "result": verdict,
               "points": npts, "seconds": round(time.time() - t0, 1)}
        print(rec, flush=True)
        out.append(rec)
        os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
        with open(os.path.join(HERE, "results", "h1_depth5_structured.json"), "w") as fh:
            json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
