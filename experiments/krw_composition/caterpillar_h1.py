"""
Stress test of H1 (D(g AND g') = D(g)+1) on "caterpillar" functions

    cat_r(x_0..x_{r-1}) = x_0 OR (x_1 AND (x_2 OR (x_3 AND ( ... x_{r-1}))))

which are read-once (so L(cat_r) = r) but cannot be balanced without
duplicating leaves, so they have the largest depth/size slack among small
functions -- the regime where H1 is NOT implied by size additivity (Lemma 1).

Usage: python3 caterpillar_h1.py RMIN RMAX [TIMEOUT]
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from boolfn import compose, from_func  # noqa: E402
from formula_sat import depth_at_most, min_depth, tree_str  # noqa: E402

AND2 = 0b1000
OR2 = 0b1110


def caterpillar(r):
    def ev(b, i=0):
        if i == r - 1:
            return b[i]
        rest = ev(b, i + 1)
        return (b[i] | rest) if i % 2 == 0 else (b[i] & rest)
    return from_func(lambda b: ev(b), r)


def main():
    rmin, rmax = int(sys.argv[1]), int(sys.argv[2])
    timeout = float(sys.argv[3]) if len(sys.argv) > 3 else 3600
    out = []
    for r in range(rmin, rmax + 1):
        g = caterpillar(r)
        t0 = time.time()
        Dg, tree, log = min_depth(g, r)
        slack = Dg - (r - 1).bit_length()
        rec = {"r": r, "D": Dg, "L": r, "slack": slack, "formula": tree_str(tree, r, Dg),
               "depth_log": log, "t_depth": round(time.time() - t0, 2)}
        print("r=%d: D(cat)=%d, L=%d, slack=%d  [%.1fs]  %s" % (r, Dg, r, slack, time.time() - t0, rec["formula"]), flush=True)
        for name, top in (("AND", AND2), ("OR", OR2)):
            G = compose(top, 2, g, r)
            t1 = time.time()
            res, tr, pts, _ = depth_at_most(G, 2 * r, Dg, timeout=timeout)
            verdict = {False: "H1 holds (D(G) > D(g))", True: "H1 FAILS", None: "timeout"}[res]
            rec["H1_" + name] = verdict
            rec["H1_" + name + "_secs"] = round(time.time() - t1, 2)
            rec["H1_" + name + "_points"] = len(pts)
            print("   %s of two copies: %s [%.1fs, |P|=%d]" % (name, verdict, time.time() - t1, len(pts)), flush=True)
        out.append(rec)
        os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
        with open(os.path.join(HERE, "results", "caterpillar_h1.json"), "w") as fh:
            json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
