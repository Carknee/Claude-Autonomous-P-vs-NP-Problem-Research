"""Decide L_<=D(cat_r) <= s for given r, D, s (helper for caterpillar_sizedepth).
Usage: python3 cat_ld_point.py r D s [timeout]   -> appends to results/caterpillar_ld_points.json"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from caterpillar_h1 import caterpillar
from formula_sizedepth_sat import exists, to_str
r, D, s = map(int, sys.argv[1:4])
timeout = float(sys.argv[4]) if len(sys.argv) > 4 else 7200
t0 = time.time()
res, tree, pts = exists(caterpillar(r), r, D, s, timeout=timeout)
rec = {"r": r, "D": D, "s": s, "result": {True: "SAT", False: "UNSAT", None: "timeout"}[res],
       "seconds": round(time.time() - t0, 1), "points": len(pts)}
if res:
    rec["formula"] = to_str(tree)
print(rec, flush=True)
path = os.path.join(HERE, "results", "caterpillar_ld_points.json")
out = json.load(open(path)) if os.path.exists(path) else []
out.append(rec)
json.dump(out, open(path, "w"), indent=1)
