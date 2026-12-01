"""
Hypothesis H1 (AND of two disjoint copies):   D(g(x) AND g(y)) = D(g) + 1
for every non-constant g.  Equivalent (by De Morgan, D(NOT F) = D(F)) to
D(g OR g') = D(g) + 1 for every g -- but NOT on a per-representative basis:
for a fixed NPN representative g, "g AND g'" and "g OR g'" (= NOT(NOT g AND
NOT g')) are different instances, since output negation of g is part of its
NPN class.  Both forms must be tested for every representative
(correction from the session-1 adversarial review).

Known easy part (proved in approaches/A2_krw_composition.md, Lemma 1):
  L(g AND h) = L(g) + L(h) for g, h on disjoint variables, hence
  D(g AND g') >= ceil(log2(2 L(g))) = 1 + ceil(log2 L(g)).
So H1 holds automatically whenever D(g) = ceil(log2 L(g)).  The open cases are
the "depth-slack" functions with D(g) > ceil(log2 L(g)).

This script tests H1 for every NPN class g on m <= M variables that depends on
all m variables (it suffices to decide D(g AND g') <= D(g), expected UNSAT),
and records which cases are "automatic" (no slack) vs. genuinely tested.

Usage: python3 and_of_copies.py M [TIMEOUT] [WORKERS] [AND|OR]
"""
import json
import os
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from boolfn import compose, essential_vars, npn_classes, tt_str  # noqa: E402
from formula_sat import depth_at_most, min_depth  # noqa: E402

AND2 = 0b1000  # f(y0,y1) = y0 AND y1  (bit 3 = input 11)
OR2 = 0b1110   # f(y0,y1) = y0 OR y1
TOPS = {"AND": AND2, "OR": OR2}


def work(args):
    g, m, Dg, Lg, timeout, top = args
    F = compose(TOPS[top], 2, g, m)
    n = 2 * m
    slack = Dg - (Lg - 1).bit_length()
    t0 = time.time()
    if slack == 0:
        return {"g": g, "m": m, "g_bits": tt_str(g, m), "top": top, "Dg": Dg, "Lg": Lg, "slack": 0,
                "result": "H1 holds (automatic from size additivity)", "seconds": 0}
    res, tree, pts, _ = depth_at_most(F, n, Dg, timeout=timeout)
    if res is False:
        r = "H1 holds (UNSAT at d=D(g))"
    elif res is True:
        r = "H1 FAILS: D(g %s g') <= D(g)" % top
    else:
        r = "timeout"
    return {"g": g, "m": m, "g_bits": tt_str(g, m), "top": top, "Dg": Dg, "Lg": Lg, "slack": slack,
            "result": r, "points": len(pts), "seconds": round(time.time() - t0, 2)}


def main():
    M = int(sys.argv[1])
    timeout = float(sys.argv[2]) if len(sys.argv) > 2 else 1800
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    top = sys.argv[4] if len(sys.argv) > 4 else "AND"
    sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
    jobs = []
    for m in range(1, M + 1):
        reps, _ = npn_classes(m)
        for g in reps:
            if len(essential_vars(g, m)) != m:
                continue
            Dg = min_depth(g, m)[0]
            Lg = formula_size_small(g, m)
            jobs.append((g, m, Dg, Lg, timeout, top))
    print("%d classes to examine" % len(jobs), flush=True)
    out = []
    with Pool(workers) as p:
        for r in p.imap_unordered(work, jobs):
            out.append(r)
            if r["slack"] > 0:
                print("  [%s] m=%d g=%s D=%d L=%d slack=%d -> %s (%.1fs)" % (
                    top, r["m"], r["g_bits"], r["Dg"], r["Lg"], r["slack"], r["result"], r["seconds"]), flush=True)
    out.sort(key=lambda r: (r["m"], r["g"]))
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "and_of_copies_M%d%s.json" % (M, "" if top == "AND" else "_OR")), "w") as fh:
        json.dump(out, fh, indent=1)
    summ = {}
    for r in out:
        summ[r["result"]] = summ.get(r["result"], 0) + 1
    print("summary:", summ)


_LCACHE = {}


def formula_size_small(g, m):
    """Exact L(g) for m <= 4 via the closure program tools/size_closure.cpp."""
    import subprocess
    import tempfile
    if m not in _LCACHE:
        src = os.path.join(HERE, "..", "..", "tools", "size_closure.cpp")
        exe = os.path.join(tempfile.mkdtemp(prefix="pvnp_sizecl_"), "size_closure")
        subprocess.check_call(["g++", "-O2", "-o", exe, src])  # always rebuild (no stale binary)
        outp = subprocess.run([exe, str(m)], capture_output=True, text=True).stdout
        _LCACHE[m] = {int(h, 16): int(v) for h, v in (l.split() for l in outp.splitlines())}
    return _LCACHE[m][g]


if __name__ == "__main__":
    main()
