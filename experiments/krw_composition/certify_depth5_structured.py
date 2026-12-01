"""
DRUP-certify the three structured D=5 H1 instances (h1_depth5_structured.py).
For each: rerun the (deterministic) CEGAR to its UNSAT point set, regenerate
the structured CNF, produce a DRUP proof and check it with tools/drup_check.
NOTE: these certificates prove UNSAT of the CNF *with* the structural
constraints (a)-(d); that this implies D(G) > 5 rests on the proof of Lemma T
(approaches/A2b_H1_and_of_two_copies.md), which is human mathematics, not
machine-checked.
"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
sys.path.insert(0, HERE)
from boolfn import compose
from certify import certify_unsat
import h1_depth5_structured as H

out = []
for name, g, form in H.CASES:
    t0 = time.time()
    res, npts, pts = H.run(g, form, 3600)
    assert res is False, (name, form, res)
    F = compose(H.AND2 if form == "AND" else H.OR2, 2, g, H.m)
    cnf, _ = H.structured_cnf(F, pts, g, form)
    ok, msg, plen = certify_unsat(cnf, "d5_%s_%s" % (name, form), "cadical195")
    rec = {"g": name, "g_tt": format(g, "016b"), "form": form, "points": npts, "clauses": len(cnf),
           "verified": ok, "checker": msg.splitlines()[0] if msg else "", "proof_lines": plen,
           "seconds": round(time.time() - t0, 1)}
    print(rec, flush=True)
    out.append(rec)
with open(os.path.join(HERE, "results", "certificates_h1_depth5_structured.json"), "w") as fh:
    json.dump(out, fh, indent=1)
