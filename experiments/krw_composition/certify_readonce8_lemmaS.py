"""
DRUP-certify the Lemma S (survival) refutations for the 133 read-once
8-variable classes with D = 4 (h1_readonce8.py recorded them as solver
answers only).  With these, H1 for the k = 8 part no longer depends on
Lemma T' (only on the elementary Lemma S and ell = 8 = #essential variables).
Usage: python3 certify_readonce8_lemmaS.py      Output: results/h1_readonce8_lemmaS.json (resumable)
"""
import ast, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
sys.path.insert(0, HERE)
from certify import certify_unsat  # noqa: E402
import h1_readonce8 as RO  # noqa: E402
import h1_survival as HS  # noqa: E402

src = json.load(open(os.path.join(HERE, "results", "h1_readonce8_final.json")))
path = os.path.join(HERE, "results", "h1_readonce8_lemmaS.json")
done = {r["key"]: r for r in json.load(open(path))} if os.path.exists(path) else {}
for r in src:
    t = ast.literal_eval(r["tree"])
    g = RO.truth_table(t)
    assert "%064x" % g == r["g_tt_hex"]
    for form in ("AND", "OR"):
        key = r["tree"] + "|" + form
        if key in done:
            continue
        t0 = time.time()
        res, pts, cnf = HS.run(g, 8, 4, 8, form, 3600)
        rec = {"key": key, "result": {False: "UNSAT", True: "SAT -- H1 FAILS", None: "timeout"}[res], "points": len(pts)}
        if res is False:
            ok, msg, plen = certify_unsat(cnf, "ro8S", "cadical195")
            rec["certificate"] = {"verified": ok, "checker": msg.splitlines()[0]}
        rec["seconds"] = round(time.time() - t0, 1)
        print(json.dumps(rec), flush=True)
        done[key] = rec
        json.dump([done[k] for k in sorted(done)], open(path, "w"), indent=1)
