"""
Open small case of the KRW sweep:  F = XOR_2 o EXACT1_3,
F(x, y) = E(x) XOR E(y),  E = "exactly one of three bits" (D(E)=4, L(E)=8).
Known: 5 <= D(F) <= 6  (Khrapchenko gives L(F) >= 26.46, so D >= 5; substitution gives 6).
D(F) = 5 would be a composition with defect 1; D(F) = 6 means defect 0.
Usage: python3 open_case_xor_exact1.py [TIMEOUT]
"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from boolfn import compose
from formula_sat import depth_at_most, tree_str
from khrapchenko import khrapchenko_bound

E1 = 0b00010110
F = compose(0b0110, 2, E1, 3)
timeout = float(sys.argv[1]) if len(sys.argv) > 1 else 3600
kb, _ = khrapchenko_bound(F, 6)
t0 = time.time()
res, tree, pts, _ = depth_at_most(F, 6, 5, lex_sb=True, timeout=timeout)
rec = {"function": "XOR2 o EXACT1_3", "khrapchenko_L_lb": float(kb), "tested_depth": 5,
       "result": {True: "D(F) <= 5 (DEFECT 1)", False: "D(F) = 6 (defect 0)", None: "timeout"}[res],
       "formula": tree_str(tree, 6, 5) if tree else "", "points": len(pts), "seconds": round(time.time() - t0, 1)}
print(rec, flush=True)
os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
with open(os.path.join(HERE, "results", "open_case_xor_exact1.json"), "w") as fh:
    json.dump(rec, fh, indent=1)
