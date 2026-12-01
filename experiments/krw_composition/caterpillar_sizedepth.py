"""
Size under a depth constraint for caterpillar (AND-OR path) functions

    cat_r(x_0..x_{r-1}) = x_0 OR (x_1 AND (x_2 OR (x_3 AND ( ... x_{r-1}))))

For each r: D = D(cat_r) (exact, formula_sat), then decide whether
L_{<=D}(cat_r) <= s for s = 2^{D-1} (and nearby values).  By Lemma 1'
(approaches/A2b), L_{<=D}(g) > 2^{D-1} implies H1 for g in BOTH forms:
D(g AND g') = D(g OR g') = D + 1.

Usage: python3 caterpillar_sizedepth.py RMIN RMAX [TIMEOUT_PER_CALL]
Output: results/caterpillar_sizedepth.json
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from caterpillar_h1 import caterpillar  # noqa: E402
from formula_sat import min_depth  # noqa: E402
from formula_sizedepth_sat import exists, to_str  # noqa: E402


def main():
    rmin, rmax = int(sys.argv[1]), int(sys.argv[2])
    timeout = float(sys.argv[3]) if len(sys.argv) > 3 else 3600
    path = os.path.join(HERE, "results", "caterpillar_sizedepth.json")
    out = json.load(open(path)) if os.path.exists(path) else []
    done = {rec["r"] for rec in out}
    for r in range(rmin, rmax + 1):
        if r in done:
            continue
        g = caterpillar(r)
        t0 = time.time()
        D, tree, dlog = min_depth(g, r, lex_sb=True)
        rec = {"r": r, "D": D, "depth_log": dlog, "t_depth": round(time.time() - t0, 1),
               "tight_threshold": 2 ** (D - 1), "checks": []}
        print(rec, flush=True)
        # s = r (read-once; Lemma R predicts UNSAT whenever D < r-1), then 2^{D-1}
        for s in sorted({r, 2 ** (D - 1)}):
            if s < r:
                continue
            t1 = time.time()
            res, ftree, pts = exists(g, r, D, s, timeout=timeout)
            chk = {"s": s, "result": {True: "SAT", False: "UNSAT", None: "timeout"}[res],
                   "seconds": round(time.time() - t1, 1), "points": len(pts)}
            if res:
                chk["formula"] = to_str(ftree)
            rec["checks"].append(chk)
            print(r, chk, flush=True)
        c = {ch["s"]: ch["result"] for ch in rec["checks"]}
        thr = 2 ** (D - 1)
        if c.get(thr) == "UNSAT":
            rec["verdict"] = "L_<=D > 2^(D-1): H1 holds (both forms) by Lemma 1'"
        elif r > thr:
            rec["verdict"] = "no slack (L = r > 2^(D-1)): H1 holds by Lemma 1"
        elif c.get(thr) == "SAT":
            rec["verdict"] = "L_<=D <= 2^(D-1): Lemma 1' does not apply"
        else:
            rec["verdict"] = "undecided"
        print(r, rec["verdict"], flush=True)
        out.append(rec)
        out.sort(key=lambda x: x["r"])
        with open(path, "w") as fh:
            json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
