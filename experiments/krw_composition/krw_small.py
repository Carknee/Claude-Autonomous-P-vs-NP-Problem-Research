"""
KRW composition experiment: exact De Morgan formula depth of block compositions.

For outer f on k variables and inner g on m variables (both depending on all
their variables) we compute
        D(f), D(g), D(f o g)   and the defect   delta = D(f) + D(g) - D(f o g) >= 0
(the upper bound D(f o g) <= D(f) + D(g) always holds by substitution).

Equivalences used to avoid redundant work (all depth-preserving):
  * g: up to NPN.  Negating/permuting g's inputs negates/permutes variables
       in every block of f o g (depth-preserving).  Negating g's output:
       f o (NOT g) = f' o g with f'(y) = f(NOT y_1, ..., NOT y_k); since f is
       NOT reduced under input negations (next item), f' is again in the
       outer list (up to permutation / output negation), so f o (NOT g) is
       covered by f' o g.
  * f: up to permutation of inputs (permutes blocks) and output negation
       (D(NOT F) = D(F) by De Morgan).  Input negations of f are NOT factored
       out (f(..,NOT y_j,..) o g mixes g and NOT g, which is a different function).

Usage: python3 krw_small.py K M [TIMEOUT_SECONDS] [WORKERS]
Output: results/krw_k{K}_m{M}.json
"""
import json
import os
import sys
import time
from itertools import permutations
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))

from boolfn import (compose, essential_vars, mask, npn_classes, transform,  # noqa: E402
                    tt_str)
from formula_sat import depth_at_most, min_depth, tree_str  # noqa: E402


def full_support_npn(m):
    reps, _ = npn_classes(m)
    return [g for g in reps if len(essential_vars(g, m)) == m]


def full_support_p_classes(k):
    """Functions on k vars with all vars essential, modulo input permutation and output negation."""
    seen = set()
    reps = []
    for f in range(1 << (1 << k)):
        if len(essential_vars(f, k)) != k:
            continue
        orbit = set()
        for perm in permutations(range(k)):
            for no in (0, 1):
                orbit.add(transform(f, k, perm, 0, no))
        c = min(orbit)
        if c not in seen:
            seen.add(c)
            reps.append(c)
    return sorted(reps)


def work(args):
    f, k, g, m, Df, Dg, timeout = args
    n = k * m
    F = compose(f, k, g, m)
    t0 = time.time()
    ub = Df + Dg
    # find exact depth scanning downward from ub - 1
    d = ub - 1
    best = ub
    best_tree = None
    status = "exact"
    calls = []
    while d >= 0:
        st = time.time()
        res, tree, pts, _ = depth_at_most(F, n, d, timeout=timeout)
        calls.append((d, res, round(time.time() - st, 2), len(pts)))
        if res is None:
            status = "timeout_at_d=%d" % d
            break
        if res:
            best, best_tree = d, tree
            d -= 1
        else:
            break
    return {"f": f, "k": k, "f_bits": tt_str(f, k), "g": g, "m": m, "g_bits": tt_str(g, m),
            "Df": Df, "Dg": Dg, "D_comp_upper": best, "status": status,
            "defect_lower_bound": Df + Dg - best,
            "formula": tree_str(best_tree, n, best) if best_tree else "",
            "calls": calls, "seconds": round(time.time() - t0, 2)}


def main():
    K = int(sys.argv[1]); Mm = int(sys.argv[2])
    timeout = float(sys.argv[3]) if len(sys.argv) > 3 else 600
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    fs = full_support_p_classes(K)
    gs = full_support_npn(Mm)
    Dcache = {}

    def D(h, nv):
        if (h, nv) not in Dcache:
            Dcache[(h, nv)] = min_depth(h, nv)[0]
        return Dcache[(h, nv)]
    jobs = [(f, K, g, Mm, D(f, K), D(g, Mm), timeout) for f in fs for g in gs]
    print("K=%d M=%d: %d outer classes x %d inner classes = %d compositions"
          % (K, Mm, len(fs), len(gs), len(jobs)), flush=True)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    out = []
    with Pool(workers) as p:
        for r in p.imap_unordered(work, jobs):
            out.append(r)
            print("  f=%s g=%s Df=%d Dg=%d D(fog)%s%d defect%s%d  [%s, %.1fs]" % (
                r["f_bits"], r["g_bits"], r["Df"], r["Dg"],
                "=" if r["status"] == "exact" else "<=", r["D_comp_upper"],
                "=" if r["status"] == "exact" else ">=", r["defect_lower_bound"],
                r["status"], r["seconds"]), flush=True)
    out.sort(key=lambda r: (r["f"], r["g"]))
    with open(os.path.join(HERE, "results", "krw_k%d_m%d.json" % (K, Mm)), "w") as fh:
        json.dump(out, fh, indent=1)
    hist = {}
    for r in out:
        key = (r["defect_lower_bound"], r["status"] == "exact")
        hist[key] = hist.get(key, 0) + 1
    print("summary (defect, exact?) -> count:", hist)


if __name__ == "__main__":
    main()
