"""
Certificates for the hypotheses used by the Lemma S test of cat11
(h1_survival.py cat11_AND/cat11_OR run with --no-hyp-cert):
  (1) D(cat11) >= 5: the depth-4 CNF on a CEGAR point set is UNSAT (DRUP);
  (2) L_<=5(cat11) >= 14: the size-depth CNF "depth <= 5, <= 13 leaves" on a
      CEGAR point set is UNSAT (DRUP).  Its CNF and proof (643 MB) were
      produced by an earlier run of h1_survival.do_case (same code path:
      formula_sizedepth_sat.exists + sizedepth_cnf + certify_unsat) and checked
      separately with drup_check v2; pass the CNF path, its proof path and the
      checker log to record them here (sha256 of the CNF is stored).
Usage: python3 cat11_hypotheses.py [L_CNF L_PROOF L_CHECK_LOG]
Output: results/cat11_hypotheses.json
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from caterpillar_h1 import caterpillar  # noqa: E402
from certify import certify_unsat  # noqa: E402
from formula_sat import depth_at_most, depth_cnf  # noqa: E402

path = os.path.join(HERE, "results", "cat11_hypotheses.json")
out = json.load(open(path)) if os.path.exists(path) else {}
g = caterpillar(11)
if "D_lower_bound" not in out:
    res, _, pts, _ = depth_at_most(g, 11, 4)
    assert res is False
    ok, msg, plen = certify_unsat(depth_cnf(g, 11, 4, pts)[0], "cat11_D", "cadical195")
    out["D_lower_bound"] = {"claim": "D(cat11) >= 5", "verified": ok, "checker": msg.splitlines()[0],
                            "points": len(pts), "proof_lines": plen}
    print(out["D_lower_bound"], flush=True)
if len(sys.argv) == 4:
    cnf, prf, log = sys.argv[1:]
    h = hashlib.sha256(open(cnf, "rb").read()).hexdigest()
    lines = open(log).read().strip().splitlines()
    out["L_lower_bound"] = {"claim": "L_<=5(cat11) >= 14", "cnf_sha256": h,
                            "proof_bytes": os.path.getsize(prf), "checker_output": lines,
                            "verified": any(l.startswith("VERIFIED") for l in lines)}
    print(out["L_lower_bound"], flush=True)
json.dump(out, open(path, "w"), indent=1)
