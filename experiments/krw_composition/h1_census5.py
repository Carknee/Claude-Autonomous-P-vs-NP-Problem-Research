"""
H1 for every 5-input function g with D(g) = 4 and depth/size slack.

Input: results/slack5_census.txt from tools/slack5_census.cpp (exhaustive:
one line per NPN class of full-support 5-input functions with D = 4 and
L_{<=4} <= 8: "<tt hex> <L_{<=4}> <orbit size>").  Every other g on <= 5
variables with D(g) <= 4 is covered elsewhere: L_{<=D}(g) > 2^{D-1} gives H1
by Lemma 1'; slack with D <= 3 forces L <= 4 leaves, hence <= 4 essential
variables (the m <= 4 results); non-full support reduces to m <= 4.

For each class and each form (AND/OR) this runs h1_survival.do_case-style
checks with Lemma S (valid for every g; ell = L_{<=4}(g)):
  * D(g) >= 4 (DRUP-certified) and an explicit depth-4 formula;
  * ell <= L_{<=4}(g) (DRUP-certified);
  * the survival-constrained depth-4 CNF for G is UNSAT (DRUP-certified).
Results: results/h1_census5.json (resumable; keyed by "tt_form").

Usage: python3 h1_census5.py [SHARD NSHARDS] [--timeout=SECONDS]
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import h1_survival as HS  # noqa: E402


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    timeout = 1800.0
    for a in sys.argv[1:]:
        if a.startswith("--timeout="):
            timeout = float(a.split("=", 1)[1])
    shard, nsh = (int(args[0]), int(args[1])) if len(args) == 2 else (0, 1)
    classes = []
    for line in open(os.path.join(HERE, "results", "slack5_census.txt")):
        h, L, orb = line.split()
        classes.append((int(h, 16), int(L), int(orb)))
    path = os.path.join(HERE, "results", "h1_census5_shard%d.json" % shard)
    done = {r["key"]: r for r in json.load(open(path))} if os.path.exists(path) else {}
    for idx, (g, L, orb) in enumerate(classes):
        if idx % nsh != shard:
            continue
        for form in ("AND", "OR"):
            key = "%08x_%s" % (g, form)
            if key in done:
                continue
            name = "c5_" + key
            HS.CASES[name] = (g, 5, 4, L, form)
            rec = HS.do_case(name, timeout=timeout)
            rec["key"] = key
            rec["orbit"] = orb
            done[key] = rec
            print(json.dumps({k: rec[k] for k in ("key", "ell", "survival", "points", "survival_seconds")}), flush=True)
            with open(path, "w") as fh:
                json.dump([done[k] for k in sorted(done)], fh, indent=1)


if __name__ == "__main__":
    main()
