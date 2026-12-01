"""Decide D(cat_r) <= d (find and verify a depth-d formula, or UNSAT).
Usage: python3 cat_depth_point.py r d [timeout]  -> appends to results/caterpillar_depth_points.json
Monotonicity: cat_{r-1} is a restriction of cat_r (fix x_{r-1} to the identity of the
last gate), so D(cat_r) >= D(cat_{r-1}); with D(cat_11) = 5 this gives D(cat_r) >= 5 for r >= 11."""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from caterpillar_h1 import caterpillar
from formula_sat import depth_at_most, eval_tree, tree_str
r, d = int(sys.argv[1]), int(sys.argv[2])
timeout = float(sys.argv[3]) if len(sys.argv) > 3 else 7200
g = caterpillar(r)
t0 = time.time()
res, tree, pts, _ = depth_at_most(g, r, d, lex_sb=True, timeout=timeout)
rec = {"r": r, "d": d, "result": {True: "SAT (D <= d)", False: "UNSAT (D > d)", None: "timeout"}[res],
       "seconds": round(time.time() - t0, 1), "points": len(pts)}
if res:
    assert eval_tree(tree, r, d) == g
    rec["formula"] = tree_str(tree, r, d)
print(rec, flush=True)
path = os.path.join(HERE, "results", "caterpillar_depth_points.json")
out = json.load(open(path)) if os.path.exists(path) else []
out.append(rec)
json.dump(out, open(path, "w"), indent=1)
