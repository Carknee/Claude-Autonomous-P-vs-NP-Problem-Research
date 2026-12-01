"""
Hard-core search for H1: does the CROSS already force depth D(g)+1?

For G = g(x) AND g(y) (or g(x) OR g(y)) and anchors x*, y* with
g(x*) = g(y*) = c  (c = 1 for AND, c = 0 for OR, so that fixing one block to
its anchor leaves the other copy of g), the cross is the point set
        C(x*, y*) = { (x, y*) : x }  U  { (x*, y) : y }      (|C| = 2^(m+1) - 1).
On C, G restricted is "two copies of g glued at (x*, y*)".  If no depth-D(g)
formula agrees with G on C, then H1 for g follows from a statement about this
much smaller partial function -- a possible route to a human proof.

We test the diagonal anchors x* = y* first (all of them), then, if none works,
up to MAXPAIRS off-diagonal pairs.

Usage: python3 h1_cross_core.py [MAXPAIRS]
Output: results/h1_cross_core.json
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
sys.path.insert(0, HERE)
from boolfn import compose, essential_vars, npn_classes, tt_str  # noqa: E402
from formula_sat import depth_cnf, min_depth  # noqa: E402
from and_of_copies import formula_size_small  # noqa: E402
from pysat.solvers import Solver  # noqa: E402

AND2, OR2 = 0b1000, 0b1110


def cross_points(m, xs, ys):
    pts = set()
    for x in range(1 << m):
        pts.add(x | (ys << m))
    for y in range(1 << m):
        pts.add(xs | (y << m))
    return sorted(pts)


def unsat_on(F, n, d, pts):
    cnf, _ = depth_cnf(F, n, d, pts)
    with Solver(name="cadical195", bootstrap_with=cnf) as s:
        return not s.solve()


def main():
    maxpairs = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    out = []
    m = 4
    reps, _ = npn_classes(m)
    for g in reps:
        if len(essential_vars(g, m)) < 3:
            continue
        Dg = min_depth(g, m)[0]
        Lg = formula_size_small(g, m)
        if Dg == (Lg - 1).bit_length():
            continue
        for name, top, c in (("AND", AND2, 1), ("OR", OR2, 0)):
            F = compose(top, 2, g, m)
            anchors = [t for t in range(1 << m) if ((g >> t) & 1) == c]
            t0 = time.time()
            found = None
            tried = 0
            for a in anchors:  # diagonal
                tried += 1
                if unsat_on(F, 2 * m, Dg, cross_points(m, a, a)):
                    found = (a, a)
                    break
            if found is None:
                for a in anchors:
                    for b in anchors:
                        if a == b or tried >= len(anchors) + maxpairs:
                            continue
                        tried += 1
                        if unsat_on(F, 2 * m, Dg, cross_points(m, a, b)):
                            found = (a, b)
                            break
                    if found:
                        break
            rec = {"g": tt_str(g, m), "form": name, "D": Dg, "L": Lg,
                   "cross_forces_D_plus_1": found is not None,
                   "anchor": found, "anchors_tried": tried, "seconds": round(time.time() - t0, 1)}
            print(rec, flush=True)
            out.append(rec)
            os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
            with open(os.path.join(HERE, "results", "h1_cross_core.json"), "w") as fh:
                json.dump(out, fh, indent=1)
    yes = sum(r["cross_forces_D_plus_1"] for r in out)
    print("cross suffices in %d of %d instances" % (yes, len(out)))


if __name__ == "__main__":
    main()
