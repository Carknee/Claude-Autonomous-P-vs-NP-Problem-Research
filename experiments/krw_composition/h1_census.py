"""
H1 for every NPN class in a slack census file (generic version of
h1_census5.py).  Census files come from tools/slack5_census.cpp (n = 5),
tools/slack_census64.cpp (n <= 6) or tools/slack_census_patterns.cpp (n <= 7;
used for n = 7): one line per NPN class of full-support n-input functions
with D = 4 and L_{<=4} <= 8: "<tt hex> <L_{<=4}> <orbit>".

Note on labels: with --no-hyp-cert, each record says "hypothesis_certificates":
"certified separately", and "all_certificates_verified" covers ONLY the
survival certificate.  The hypotheses are then certified by
certify_census_hyp.py (results/hyp_<census>_final.json); until that file
exists they rest on the census and the solver assertions in do_case.

For each class and form: Lemma S with ell = L_{<=4}(g) (exact, from the
exhaustive census), survival-constrained depth-4 CNF for G, DRUP-certified
UNSAT.  Hypothesis certificates (D(g) >= 4 and L_{<=4}(g) >= ell by SAT +
DRUP) are produced too unless --no-hyp-cert (the census itself is an
exhaustive computation of exactly these quantities).

Usage: python3 h1_census.py CENSUS_FILE M SHARD NSHARDS [--timeout=S] [--no-hyp-cert]
Output: results/h1_<census-basename>_shard<k>.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import h1_survival as HS  # noqa: E402


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    census, m, shard, nsh = args[0], int(args[1]), int(args[2]), int(args[3])
    timeout, hyp = 1800.0, True
    for a in sys.argv[1:]:
        if a.startswith("--timeout="):
            timeout = float(a.split("=", 1)[1])
        if a == "--no-hyp-cert":
            hyp = False
    base = os.path.splitext(os.path.basename(census))[0]
    path = os.path.join(HERE, "results", "h1_%s_shard%d.json" % (base, shard))
    done = {r["key"]: r for r in json.load(open(path))} if os.path.exists(path) else {}
    classes = [(int(h, 16), int(L), int(o)) for h, L, o in (l.split() for l in open(census))]
    for idx, (g, L, orb) in enumerate(classes):
        if idx % nsh != shard:
            continue
        for form in ("AND", "OR"):
            key = "%x_%s" % (g, form)
            if key in done:
                continue
            name = "c%d_%s" % (m, key)
            HS.CASES[name] = (g, m, 4, L, form)
            rec = HS.do_case(name, timeout=timeout, certify_hyp=hyp)
            rec["key"], rec["orbit"] = key, orb
            done[key] = rec
            print(json.dumps({k: rec[k] for k in ("key", "ell", "survival", "points", "survival_seconds")}), flush=True)
            with open(path, "w") as fh:
                json.dump([done[k] for k in sorted(done)], fh, indent=1)


if __name__ == "__main__":
    main()
