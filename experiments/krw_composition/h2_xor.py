"""
H2 -- the exact KRW statement for the outer function XOR_2:

    D(g(x) XOR g(y)) = D(g) + 2       (g non-constant, y a disjoint copy)

Upper bound: XOR(a, b) = (a AND NOT b) OR (NOT a AND b) and D(NOT g) = D(g).
Lower bound: we refute "depth <= d" for G = g XOR g' with d = D(g) + 1.

Survival constraint (Lemma S for XOR).  Let phi be a formula of depth <= d
for G.  For EVERY b in {0,1}^m, substituting y = b turns phi into a formula
of depth <= d computing g(x) XOR g(b), i.e. g or NOT g; by De Morgan
L_{<=d}(NOT g) = L_{<=d}(g).  So after constant propagation at least
ell = L_{<=d}(g) x-leaves survive, for every b; symmetrically for y.  (Unlike
AND/OR, every input is an anchor.  No analogue of condition (c) is used.)
Counting alone never decides H2: L_{<=D+1}(g) <= L_{<=D}(g) <= 2^D.

Certification.  UNSAT of the depth-d CNF + survival constraints (DRUP-checked)
proves D(G) >= d + 1 = D + 2, given only the hypothesis ell <= L_{<=d}(g),
which is certified separately (size-under-depth UNSAT at ell - 1).  Together
with the explicit upper bound D(G) <= D(g) + 2 this also certifies D(g) >= D,
so the per-instance claim is exactly "D(G) = D(g) + 2" given D(g) <= D (an
explicit depth-D formula for g, checked on all inputs).

Invariance: XOR(NOT g, NOT g') = XOR(g, g') and XOR(NOT g, g') = NOT XOR(g, g'),
so one instance per NPN class suffices.

Usage: python3 h2_xor.py selftest
       python3 h2_xor.py run M SHARD NSHARDS [--timeout=S]   (all full-support NPN classes on M <= 4 variables)
Output: results/h2_xor_m<M>_shard<k>.json
"""
import itertools
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
sys.path.insert(0, HERE)
from boolfn import compose  # noqa: E402
from certify import certify_unsat  # noqa: E402
from formula_sat import decode_tree, depth_at_most, eval_tree  # noqa: E402
from formula_sizedepth_sat import exists as sd_exists, min_leaves, sizedepth_cnf  # noqa: E402
from pysat.solvers import Solver  # noqa: E402
import h1_pairs as HP  # noqa: E402

XOR2 = 0b0110


def h2_cnf(F, pts, g, m, d, ell, lex_sb=True):
    allv = list(range(1 << m))
    return HP.pairs_cnf(F, pts, g, m, ell, g, m, ell, d, "AND", use_c=False, lex_sb=lex_sb,
                        anchors=(allv, allv))


def run_h2(g, m, d, ell, timeout, seed=0):
    n = 2 * m
    F = compose(XOR2, 2, g, m)
    rng = random.Random(seed)
    allpts = list(range(1 << n))
    pts = set([b << m for b in range(1 << m)] + list(range(1 << m)))
    pts |= set(rng.sample(allpts, min(24, len(allpts))))
    t0 = time.time()
    while True:
        cnf, pool = h2_cnf(F, sorted(pts), g, m, d, ell)
        with Solver(name="cadical195", bootstrap_with=cnf) as s:
            ok = None
            while ok is None:
                if time.time() - t0 > timeout:
                    return None, sorted(pts), None
                s.conf_budget(20000)
                ok = s.solve_limited()
            if not ok:
                return False, sorted(pts), cnf
            tree = decode_tree(s.get_model(), pool, n, d)
        diff = eval_tree(tree, n, d) ^ F
        if diff == 0:
            return True, sorted(pts), tree
        pts.add(rng.choice([t for t in allpts if (diff >> t) & 1]))


def npn_classes(m):
    """Canonical truth tables of NPN classes of functions with exactly m essential variables."""
    P = 1 << m
    full = (1 << P) - 1
    T = [(p, nb) for p in itertools.permutations(range(m)) for nb in range(P)]

    def tr(t, perm, neg):
        r = 0
        for x in range(P):
            if (t >> x) & 1:
                y = 0
                for i in range(m):
                    if (x >> i) & 1:
                        y |= 1 << perm[i]
                r |= 1 << (y ^ neg)
        return r

    def essential(t):
        return all(any(((t >> x) & 1) != ((t >> (x ^ (1 << i))) & 1) for x in range(P)) for i in range(m))
    seen, out = set(), []
    for t in range(1, full):
        if t in seen or not essential(t):
            continue
        orbit = set()
        for p, nb in T:
            u = tr(t, p, nb)
            orbit.add(u)
            orbit.add(full ^ u)
        seen |= orbit
        out.append(min(orbit))
    return sorted(out)


def do_class(g, m, timeout, maxD=99):
    rec = {"g": "%x" % g, "m": m}
    t0 = time.time()
    D = 0
    while True:
        res, tree, _, _ = depth_at_most(g, m, D)
        if res:
            assert eval_tree(tree, m, D) == g
            break
        D += 1
    rec["D_g_upper"] = D                       # explicit depth-D formula, checked on all inputs
    if D > maxD:
        rec["result"] = "skipped (D(g) > %d)" % maxD
        return rec
    d = D + 1
    ell, _, _ = min_leaves(g, m, d, 1, 1 << d)
    rec["ell"] = ell
    if ell > 1:
        r, _, pts = sd_exists(g, m, d, ell - 1)
        assert r is False
        ok, msg, _ = certify_unsat(sizedepth_cnf(g, m, d, ell - 1, pts)[0], "h2L", "cadical195")
        rec["ell_certificate"] = {"claim": "L_<=%d(g) >= %d" % (d, ell), "verified": ok,
                                  "checker": msg.splitlines()[0] if msg else ""}
    res, pts, extra = run_h2(g, m, d, ell, timeout)
    rec["points"] = len(pts)
    rec["result"] = {False: "UNSAT: D(g XOR g') >= %d = D(g) + 2 (defect 0)" % (D + 2),
                     True: "SAT: depth-%d formula for g XOR g' -- H2 FAILS" % d, None: "timeout"}[res]
    if res is False:
        ok, msg, plen = certify_unsat(extra, "h2S", "cadical195")
        rec["certificate"] = {"verified": ok, "checker": msg.splitlines()[0] if msg else ""}
    elif res is True:
        rec["formula"] = repr(extra)
    rec["seconds"] = round(time.time() - t0, 1)
    return rec


def selftest(seed=1):
    """Positive control: at depth D(g) + 2 a formula for g XOR g' exists, so the
    survival CNF with ell = L_{<=D+2}(g) must be SAT (decoded formula verified)."""
    from caterpillar_h1 import caterpillar
    # small cases only: finding depth-(D+2) formulas is itself slow beyond ~6 variables
    # (MAJ3 at depth 5 on 6 variables did not finish in 10 min)
    x0_or_x1x2 = sum(1 << t for t in range(8) if (t & 1) or (t >> 1) == 3)
    cases = [(0b10, 1), (0b1000, 2), (0b0110, 2), (x0_or_x1x2, 3), (caterpillar(3), 3)]
    n_ok = 0
    for g, m in cases:
        D = 0
        while not depth_at_most(g, m, D)[0]:
            D += 1
        d = D + 2
        ell = min_leaves(g, m, d, 1, 1 << d)[0]
        res, _, tree = run_h2(g, m, d, ell, 1800, seed)
        assert res is True, "control failed for g=%x" % g
        n_ok += 1
    print("selftest (H2 positive controls at depth D+2): %d/%d SAT with verified formulas" % (n_ok, len(cases)))
    return n_ok == len(cases)


def main():
    if sys.argv[1] == "selftest":
        sys.exit(0 if selftest() else 1)
    assert sys.argv[1] == "run"
    m, shard, nsh = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    timeout = 3600
    for a in sys.argv[5:]:
        if a.startswith("--timeout="):
            timeout = int(a.split("=")[1])
    classes = npn_classes(m)
    only = [a.split("=")[1] for a in sys.argv[5:] if a.startswith("--only=")]
    if only:                                   # restrict to given classes (hex), e.g. --only=16
        classes = [g for g in classes if "%x" % g in only[0].split(",")]
    tag = "".join("_" + a.split("=")[1] for a in sys.argv[5:] if a.startswith("--tag="))
    path = os.path.join(HERE, "results", "h2_xor_m%d%s_shard%d.json" % (m, tag, shard))
    done = {r["g"]: r for r in json.load(open(path))} if os.path.exists(path) else {}
    retry = "--retry-timeouts" in sys.argv
    if retry:
        done = {k: r for k, r in done.items() if r["result"] != "timeout"}
    print("m = %d: %d NPN classes with full support (shard %d/%d)" % (m, len(classes), shard, nsh), flush=True)
    for idx, g in enumerate(classes):
        if idx % nsh != shard or ("%x" % g) in done:
            continue
        maxD = int(([a.split("=")[1] for a in sys.argv[5:] if a.startswith("--maxD=")] or ["99"])[0])
        rec = do_class(g, m, timeout, maxD)
        print(json.dumps(rec), flush=True)
        done[rec["g"]] = rec
        with open(path, "w") as fh:
            json.dump([done[k] for k in sorted(done)], fh, indent=1)


if __name__ == "__main__":
    main()
