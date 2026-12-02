"""
Run the Lemma S survival refutation for one h1_survival CASE WITHOUT
re-establishing its hypotheses (D(g) = D and ell <= L_{<=D}(g)), for cases
whose hypotheses are certified elsewhere (e.g. results/cat11_hypotheses.json).
The UNSAT answer is DRUP-certified as usual.

Usage: python3 survival_only.py CASE [--timeout=S]
Output: results/survival_only.json (merged by case name)
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
sys.path.insert(0, HERE)
from certify import certify_unsat  # noqa: E402
import h1_survival as HS  # noqa: E402


def main():
    name = sys.argv[1]
    timeout = 3600
    for a in sys.argv[2:]:
        if a.startswith("--timeout="):
            timeout = int(a.split("=")[1])
    g, m, d, ell, form = HS.CASES[name][:5]
    limit = HS.CASES[name][5] if len(HS.CASES[name]) > 5 else None
    t0 = time.time()
    res, pts, cnf = HS.run(g, m, d, ell, form, timeout, limit=limit)
    rec = {"case": name, "m": m, "D": d, "ell": ell, "form": form, "anchor_limit": limit, "points": len(pts),
           "survival": {False: "UNSAT: D(G) > %d, H1 holds (Lemma S)" % d,
                        True: "SAT: depth-%d formula for G found -- H1 FAILS" % d, None: "timeout"}[res],
           "hypotheses": "not re-checked here; certified elsewhere",
           "survival_seconds": round(time.time() - t0, 1)}
    if res is False:
        ok, msg, plen = certify_unsat(cnf, "so_" + name, "cadical195")
        rec["survival_certificate"] = {"verified": ok, "checker": msg.splitlines()[0] if msg else "",
                                       "proof_lines": plen}
        if not ok:
            rec["survival"] = "UNSAT (solver) but certificate FAILED -- no claim"
    elif res is True:
        rec["formula"] = repr(cnf)
    print(json.dumps(rec), flush=True)
    path = os.path.join(HERE, "results", "survival_only.json")
    out = {r["case"]: r for r in json.load(open(path))} if os.path.exists(path) else {}
    out[name] = rec
    with open(path, "w") as fh:
        json.dump([out[k] for k in sorted(out)], fh, indent=1)


if __name__ == "__main__":
    main()
