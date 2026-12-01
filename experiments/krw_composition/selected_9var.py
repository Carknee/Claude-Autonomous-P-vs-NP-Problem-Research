"""
Selected 9-variable block compositions f o g (f, g on 3 variables), chosen
where formula size alone would ALLOW a defect, i.e.
    ceil(log2(L(f) * L(g))) < D(f) + D(g),
so that a defect could in principle appear.  For each we decide whether
D(f o g) <= D(f) + D(g) - 1 (SAT => defect >= 1, UNSAT => defect 0).
We also report the Khrapchenko lower bound as an independent sanity check.

Usage: python3 selected_9var.py [TIMEOUT] [MAX_TESTED_DEPTH]
Inner g = XOR_3 is skipped (KRW with inner parity is a theorem, Hastad 1998).
Pairs are processed in increasing order of the tested depth D(f)+D(g)-1.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from boolfn import compose, essential_vars, npn_classes, tt_str  # noqa: E402
from formula_sat import depth_at_most, min_depth, tree_str  # noqa: E402
from khrapchenko import khrapchenko_bound, depth_lb_from_size  # noqa: E402
from krw_small import full_support_p_classes, full_support_npn  # noqa: E402
from and_of_copies import formula_size_small  # noqa: E402


def main():
    timeout = float(sys.argv[1]) if len(sys.argv) > 1 else 1800
    maxd = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    XOR3 = 0b01101001  # NPN representative of XOR_3 / XNOR_3 (minimal truth table)
    fs = full_support_p_classes(3)
    gs = full_support_npn(3)
    D = {}
    L = {}
    for h in set(fs) | set(gs):
        D[h] = min_depth(h, 3)[0]
        L[h] = formula_size_small(h, 3)
    cands = []
    for f in fs:
        for g in gs:
            if g == XOR3 or D[f] + D[g] - 1 > maxd:
                continue
            if ((L[f] * L[g]) - 1).bit_length() < D[f] + D[g]:
                cands.append((f, g))
    cands.sort(key=lambda p: D[p[0]] + D[p[1]])
    print("%d (f,g) pairs where size permits a defect" % len(cands), flush=True)
    out = []
    for f, g in cands:
        F = compose(f, 3, g, 3)
        ub = D[f] + D[g]
        kb, _ = khrapchenko_bound(F, 9, search=False)
        t0 = time.time()
        res, tree, pts, _ = depth_at_most(F, 9, ub - 1, timeout=timeout)
        verdict = {True: "DEFECT >= 1", False: "defect 0", None: "timeout"}[res]
        rec = {"f": tt_str(f, 3), "g": tt_str(g, 3), "Df": D[f], "Dg": D[g], "Lf": L[f], "Lg": L[g],
               "khrapchenko_L_lb": float(kb), "khrapchenko_D_lb": depth_lb_from_size(kb),
               "tested_depth": ub - 1, "result": verdict, "points": len(pts),
               "formula": tree_str(tree, 9, ub - 1) if tree else "", "seconds": round(time.time() - t0, 1)}
        print("  f=%s g=%s Df=%d Dg=%d Lf=%d Lg=%d -> %s [%.1fs]" % (
            rec["f"], rec["g"], D[f], D[g], L[f], L[g], verdict, rec["seconds"]), flush=True)
        out.append(rec)
        os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
        with open(os.path.join(HERE, "results", "selected_9var.json"), "w") as fh:
            json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
