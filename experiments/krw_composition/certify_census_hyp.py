"""
DRUP-certify the hypotheses of a slack census (D(g) >= 4 and L_{<=4}(g) >= ell)
for every NPN class, as h1_census5.py did inline for n = 5.
Usage: python3 certify_census_hyp.py CENSUS_FILE M SHARD NSHARDS
Output: results/hyp_<census-basename>_shard<k>.json (resumable)
"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from certify import certify_unsat  # noqa: E402
from formula_sat import depth_at_most, depth_cnf  # noqa: E402
from formula_sizedepth_sat import exists as sd_exists, sizedepth_cnf  # noqa: E402

census, m, shard, nsh = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
base = os.path.splitext(os.path.basename(census))[0]
path = os.path.join(HERE, "results", "hyp_%s_shard%d.json" % (base, shard))
done = {r["g"]: r for r in json.load(open(path))} if os.path.exists(path) else {}
for idx, line in enumerate(open(census)):
    if idx % nsh != shard:
        continue
    h, L, orb = line.split()
    g, ell = int(h, 16), int(L)
    if h in done:
        continue
    t0 = time.time()
    res, _, pts, _ = depth_at_most(g, m, 3)
    assert res is False
    ok1, msg1, _ = certify_unsat(depth_cnf(g, m, 3, pts)[0], "hypD", "cadical195")
    res2, _, pts2 = sd_exists(g, m, 4, ell - 1)
    assert res2 is False
    ok2, msg2, _ = certify_unsat(sizedepth_cnf(g, m, 4, ell - 1, pts2)[0], "hypL", "cadical195")
    rec = {"g": h, "ell": ell, "D_ge_4": {"verified": ok1, "checker": msg1.splitlines()[0]},
           "L_ge_ell": {"verified": ok2, "checker": msg2.splitlines()[0]}, "seconds": round(time.time() - t0, 1)}
    print(json.dumps(rec), flush=True)
    done[h] = rec
    json.dump([done[k] for k in sorted(done)], open(path, "w"), indent=1)
