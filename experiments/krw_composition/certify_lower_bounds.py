"""
Certify depth lower bounds  D(F) > d  with DRUP proofs checked by our own
checker (tools/drup_check).

For each (label, F, n, d): run the CEGAR loop to obtain an input subset P on
which no complete depth-d tree agrees with F (UNSAT), then regenerate that CNF,
solve it with a proof-producing solver, and check the proof independently.
A VERIFIED result is a machine-checked certificate that no De Morgan formula
of depth <= d computes F (modulo the correctness of the CNF generator, which
is validated separately against an exhaustive closure computation for n <= 4).

Usage:
  python3 certify_lower_bounds.py h1 M      # H1 instances: D(g AND g') > D(g) and D(g OR g') > D(g), slack classes, m <= M
  python3 certify_lower_bounds.py cat RMIN RMAX
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from boolfn import compose, essential_vars, npn_classes, tt_str  # noqa: E402
from formula_sat import depth_at_most, depth_cnf, min_depth  # noqa: E402
from certify import certify_unsat  # noqa: E402

AND2 = 0b1000
OR2 = 0b1110


def certify(F, n, d, tag, solver="cadical195", timeout=1800, lex_sb=True):
    """CEGAR to an UNSAT point set, then a DRUP proof of that CNF checked by
    tools/drup_check.  The same encoding (lex_sb flag) is used for the CEGAR and
    the certified CNF; both encodings are sound (validated vs closure, n <= 4)."""
    t0 = time.time()
    res, _, pts, _ = depth_at_most(F, n, d, timeout=timeout, lex_sb=lex_sb)
    if res is not False:
        return {"tag": tag, "status": "not certified (CEGAR result=%s)" % res,
                "seconds": round(time.time() - t0, 1)}
    cnf, _ = depth_cnf(F, n, d, pts, lex_sb=lex_sb)
    ok, msg, plen = certify_unsat(cnf, tag.replace(" ", "_"), solver)
    return {"tag": tag, "n": n, "d": d, "points": len(pts), "clauses": len(cnf),
            "verified": ok, "checker": msg.splitlines()[0] if msg else "",
            "proof_lines": plen, "lex_sb": lex_sb, "seconds": round(time.time() - t0, 1)}


def main():
    mode = sys.argv[1]
    out = []
    if mode == "h1":
        sys.path.insert(0, HERE)
        from and_of_copies import formula_size_small
        M = int(sys.argv[2])
        for m in range(2, M + 1):
            reps, _ = npn_classes(m)
            for g in reps:
                if len(essential_vars(g, m)) != m:
                    continue
                Dg = min_depth(g, m)[0]
                Lg = formula_size_small(g, m)
                if Dg == (Lg - 1).bit_length():
                    continue
                for name, top in (("AND", AND2), ("OR", OR2)):
                    F = compose(top, 2, g, m)
                    r = certify(F, 2 * m, Dg, "H1 %s m=%d g=%s" % (name, m, tt_str(g, m)))
                    print(r, flush=True)
                    out.append(r)
        fn = "certificates_h1_M%d.json" % M
    elif mode == "cat":
        sys.path.insert(0, HERE)
        from caterpillar_h1 import caterpillar
        for r_ in range(int(sys.argv[2]), int(sys.argv[3]) + 1):
            g = caterpillar(r_)
            Dg = min_depth(g, r_)[0]
            for name, top in (("AND", AND2), ("OR", OR2)):
                F = compose(top, 2, g, r_)
                r = certify(F, 2 * r_, Dg, "H1 caterpillar r=%d %s" % (r_, name))
                print(r, flush=True)
                out.append(r)
        fn = "certificates_caterpillar.json"
    else:
        raise SystemExit("unknown mode")
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", fn), "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
