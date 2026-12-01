"""
The five KRW compositions with k, m <= 3 still undecided between defect 0 and 1
(5 <= D(f o g) <= 6):  XOR2 o EXACT1_3, and f o XOR2 for
f in {00010110 (EXACT1_3), 00101001, 01101000, 01101011}  (D(f) = 4).
Decide D(f o g) <= 5 with lex symmetry breaking and a long time limit, in parallel.
D <= 5 would be the first composition with defect 1; UNSAT means defect 0.
Usage: python3 open_defect_cases.py [TIMEOUT] [WORKERS]
"""
import json, os, sys, time
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from boolfn import compose, tt_str
from formula_sat import depth_at_most, tree_str

XOR2 = 0b0110
CASES = [("XOR2", XOR2, 2, "EXACT1_3", 0b00010110, 3)] + \
        [(tt_str(f, 3), f, 3, "XOR2", XOR2, 2) for f in (0b00010110, 0b00101001, 0b01101000, 0b01101011)]


def work(args):
    (fn, f, k, gn, g, m), timeout = args
    F = compose(f, k, g, m)
    t0 = time.time()
    res, tree, pts, _ = depth_at_most(F, k * m, 5, lex_sb=True, timeout=timeout)
    return {"f": fn, "g": gn, "tested_depth": 5,
            "result": {True: "D <= 5 (DEFECT 1)", False: "D = 6 (defect 0)", None: "timeout"}[res],
            "formula": tree_str(tree, k * m, 5) if tree else "", "points": len(pts),
            "seconds": round(time.time() - t0, 1)}


if __name__ == "__main__":
    timeout = float(sys.argv[1]) if len(sys.argv) > 1 else 7200
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    out = []
    with Pool(workers) as p:
        for r in p.imap_unordered(work, [(c, timeout) for c in CASES]):
            print(r, flush=True)
            out.append(r)
            with open(os.path.join(HERE, "results", "open_defect_cases.json"), "w") as fh:
                json.dump(out, fh, indent=1)
