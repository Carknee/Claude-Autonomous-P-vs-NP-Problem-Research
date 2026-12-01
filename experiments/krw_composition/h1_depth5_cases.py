"""
The two hardest H1 instances for m <= 4: slack classes with D(g) = 5, L(g) = 16
  g1 = 0001011001101001  (weight(x) in {0, 2})
  g2 = 0001011011101001
in both forms G = g(x) AND g(y) and G = g(x) OR g(y)  (4 instances).

Extra VALID constraint used to help the solver:
  By Lemma 1, L(G) = 2 L(g) = 32 = 2^5.  A formula of depth <= 5 has at most 32
  leaves, so any depth-5 formula for G has exactly 32 leaves: it is the complete
  tree with no padding, and (restricting y, then x) exactly 16 leaves read
  x-variables and 16 read y-variables.  Therefore adding
      "exactly 16 of the 32 leaf slots select an x-literal"
  to the depth-5 CNF on any point subset P keeps every genuine depth-5 formula
  for G satisfying it; UNSAT of the constrained CNF still proves D(G) > 5.
  (SAT answers are, as always, re-verified on all 256 inputs.)
Also uses the lexicographic child-order symmetry breaking (lex_sb), validated
against the closure program for n <= 4.

Usage: python3 h1_depth5_cases.py [TIMEOUT_PER_INSTANCE]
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
CASES = [("g1", 0b0001011001101001), ("g2", 0b0001011011101001)]
m, n, d = 4, 8, 5


def constrained_cnf(F, pts):
    cnf, pool = depth_cnf(F, n, d, pts, lex_sb=True)
    nleaf = 1 << d
    ind = []
    for u in range(nleaf, 2 * nleaf):
        r = pool.id(("XLEAF", u))
        xl = [pool.id(("L", u, l)) for l in range(2 * m)]  # literals of x-variables are 0..2m-1
        cnf.append([-r] + xl)
        for v in xl:
            cnf.append([r, -v])
        ind.append(r)
    card = CardEnc.equals(lits=ind, bound=nleaf // 2, top_id=pool.top, encoding=EncType.seqcounter)
    cnf.extend(card.clauses)
    return cnf, pool


def run(F, timeout, seed=0):
    rng = random.Random(seed)
    allpts = list(range(1 << n))
    pts = set(rng.sample(allpts, min(24, len(allpts))))
    t0 = time.time()
    while True:
        cnf, pool = constrained_cnf(F, sorted(pts))
        with Solver(name="cadical195", bootstrap_with=cnf) as s:
            ok = None
            while ok is None:
                if time.time() - t0 > timeout:
                    return None, len(pts)
                s.conf_budget(20000)
                ok = s.solve_limited()
            if not ok:
                return False, len(pts)
            tree = decode_tree(s.get_model(), pool, n, d)
        diff = eval_tree(tree, n, d) ^ F
        if diff == 0:
            return True, len(pts)
        pts.add(rng.choice([t for t in allpts if (diff >> t) & 1]))


def main():
    timeout = float(sys.argv[1]) if len(sys.argv) > 1 else 3600
    out = []
    for name, g in CASES:
        for form, top in (("AND", AND2), ("OR", OR2)):
            F = compose(top, 2, g, m)
            t0 = time.time()
            res, npts = run(F, timeout)
            verdict = {False: "H1 holds (D(G) = 6)", True: "H1 FAILS (D(G) = 5)", None: "timeout"}[res]
            rec = {"g": name, "g_tt": format(g, "016b"), "form": form, "result": verdict,
                   "points": npts, "seconds": round(time.time() - t0, 1)}
            print(rec, flush=True)
            out.append(rec)
            os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
            with open(os.path.join(HERE, "results", "h1_depth5_cases.json"), "w") as fh:
                json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
