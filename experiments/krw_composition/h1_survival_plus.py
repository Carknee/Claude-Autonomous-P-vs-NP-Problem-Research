"""
Lemma S+ : the root refinement of Lemma S (approaches/A2b).

Notation.  For g with D(g) = D let
  l_AND(g) = least number of leaves of a depth-<=D formula for g whose root is an AND gate
           = min { L_{<=D-1}(u) + L_{<=D-1}(v) : g = u AND v },
  l_OR(g)  = the same with an OR root,
so L_{<=D}(g) = min(l_AND, l_OR) (g is not a literal since D >= 1).

Lemma S+.  Let phi be a depth-D formula for G = g(x) op g(y) (op = AND or OR),
D = D(g), and let a be an anchor (g(a) = 1 for AND, 0 for OR).  If the root of
phi is an AND gate, then at least l_AND(g) x-leaves survive the substitution
y = a (constant propagation); if it is an OR gate, at least l_OR(g).  The same
holds with x and y exchanged.

Proof.  Substituting y = a turns phi into a formula phi_a of depth <= D that
computes g(x).  Say the root is AND with children c1, c2 (OR is dual).  If
c1|_a were the constant 0, g would be constant; if it were the constant 1,
g = c2|_a would have depth <= D-1 < D(g).  So both children survive constant
propagation, and the simplified phi_a is an AND of two simplified subformulas
F1, F2 of depth <= D-1 with g = F1 AND F2 as functions.  Its leaves are exactly
the surviving x-leaves, and their number is
leaves(F1) + leaves(F2) >= L_{<=D-1}(F1) + L_{<=D-1}(F2) >= l_AND(g).  QED
(This is valid in both forms: only "phi_a computes g" and D(g) = D are used.)

Encoding.  On top of h1_survival.survival_cnf (Lemma S with ell = L_{<=D}(g)),
for every anchor and side: "root AND -> #survivors >= l_AND" and
"root OR -> #survivors >= l_OR", as cardinality constraints over the same
survivor indicators ZZ plus k padding variables tied to the root gate literal.
If l_op > 2^{D-1} the root op is impossible outright (both sides would need
more than 2^{D-1} leaves), and a unit clause is added instead.

The values l_AND, l_OR come from formula_sizedepth_sat with the root gate
fixed (units gate(1), A(1) / NOT A(1)); the UNSAT side of each value can be
DRUP-certified (`certify=True`).

Usage: python3 h1_survival_plus.py bounds CASE...   (compute l_AND, l_OR)
       python3 h1_survival_plus.py run CASE [--timeout=S] [--no-cert]
Output: results/h1_survival_plus.json (merged by case name)
"""
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
sys.path.insert(0, HERE)
from boolfn import compose  # noqa: E402
from caterpillar_h1 import caterpillar  # noqa: E402
from certify import certify_unsat  # noqa: E402
from formula_sat import decode_tree, eval_tree  # noqa: E402
from formula_sizedepth_sat import decode, evaluate, sizedepth_cnf  # noqa: E402
from pysat.card import CardEnc, EncType  # noqa: E402
from pysat.solvers import Solver  # noqa: E402
import h1_survival as HS  # noqa: E402

AND2, OR2 = 0b1000, 0b1110

# name: (g, m, D, L_<=D(g))   (L_<=D values are certified elsewhere; see A2b)
FUNCS = {
    "cat7": (caterpillar(7), 7, 4, 8),
    "cat11": (caterpillar(11), 11, 5, 14),
}
for _name, _c in HS.CASES.items():          # g1, g2, s4_k, ... from h1_survival (same L_<=D values)
    FUNCS.setdefault(_name.rsplit("_", 1)[0], tuple(_c[:4]))


def rooted_exists(g, m, d, s, root, timeout=None, seed=0):
    """Is there a depth-<=d formula for g with <= s leaves and root gate `root`?
    Returns (True, tree, pts) / (False, None, pts) / (None, None, pts)."""
    rng = random.Random(seed)
    allpts = list(range(1 << m))
    pts = set(rng.sample(allpts, min(16, len(allpts))))
    t0 = time.time()
    while True:
        cnf, pool = rooted_cnf(g, m, d, s, sorted(pts), root)
        with Solver(name="cadical195", bootstrap_with=cnf) as sv:
            ok = None
            while ok is None:
                if timeout is not None and time.time() - t0 > timeout:
                    return None, None, sorted(pts)
                sv.conf_budget(20000)
                ok = sv.solve_limited()
            if not ok:
                return False, None, sorted(pts)
            tree = decode(sv.get_model(), pool, m, d)
        diff = evaluate(tree, m) ^ g
        if diff == 0:
            return True, tree, sorted(pts)
        pts.add(rng.choice([t for t in allpts if (diff >> t) & 1]))


def rooted_cnf(g, m, d, s, pts, root):
    cnf, pool = sizedepth_cnf(g, m, d, s, pts)
    cnf = cnf + [[pool.obj2id[("gate", 1)]],
                 [pool.obj2id[("A", 1)]] if root == "AND" else [-pool.obj2id[("A", 1)]]]
    return cnf, pool


def root_bounds(g, m, d, ell, timeout=None, certify=True, tag="g"):
    """l_AND, l_OR, scanning upward from ell up to 2^{d-1}+1 (a value above
    2^{d-1} is reported as '> 2^{d-1}', which is all Lemma S+ needs)."""
    cap = (1 << (d - 1)) + 1
    out = {}
    for root in ("AND", "OR"):
        s = ell
        rec = {"scan": []}
        while True:
            if s >= cap:
                rec["value"] = cap          # means: > 2^{d-1}
                rec["meaning"] = "> %d" % (cap - 1)
                break
            res, tree, pts = rooted_exists(g, m, d, s, root, timeout)
            rec["scan"].append([s, {True: "SAT", False: "UNSAT", None: "timeout"}[res]])
            if res is None:
                rec["value"] = None
                break
            if res:
                rec["value"] = s
                rec["meaning"] = "= %d" % s
                break
            if certify:
                ok, msg, _ = certify_unsat(rooted_cnf(g, m, d, s, pts, root)[0],
                                           "%s_root%s_%d" % (tag, root, s), "cadical195")
                rec.setdefault("certificates", []).append({"claim": "no %s-root formula with <= %d leaves" % (root, s),
                                                           "verified": ok, "checker": msg.splitlines()[0] if msg else ""})
            s += 1
        out[root] = rec
    return out


def plus_cnf(F, pts, g, m, d, ell, l_and, l_or, form, limit=None, use_c=True, lex_sb=True):
    cnf, pool = HS.survival_cnf(F, pts, g, m, d, ell, form, use_c=use_c, lex_sb=lex_sb, limit=limit)
    A1 = pool.id(("A", 1))
    half = 1 << (d - 1)
    if l_and > half:
        cnf.append([-A1])
    if l_or > half:
        cnf.append([A1])
    nleaf = 1 << d
    S = HS.anchors(g, m, form, limit)
    for side in "xy":
        for a in S:
            key = (side, a)
            zs = [pool.obj2id[("ZZ", key, u)] for u in range(nleaf, 2 * nleaf)]
            for bound, root_lit in ((l_and, A1), (l_or, -A1)):
                if bound <= ell or bound > half:
                    continue
                # root_lit -> sum(zs) >= bound ; pads are true whenever root_lit is false
                k = bound - ell
                pads = []
                for j in range(k):
                    p = pool.id(("PAD", key, root_lit > 0, j))
                    cnf += [[p, root_lit], [-p, -root_lit]]       # p <-> NOT root_lit
                    pads.append(p)
                card = CardEnc.atleast(lits=zs + pads, bound=bound, top_id=pool.top, encoding=EncType.seqcounter)
                pool.occupy(pool.top + 1, card.nv)
                pool.top = max(pool.top, card.nv)
                cnf.extend(card.clauses)
    return cnf, pool


def selftest(trials=400, seed=11):
    """Encoding exactness of the root refinement: for random complete trees
    fixed by assumptions, random g, anchors and random bounds (ell, l_AND,
    l_OR), plus_cnf is SAT iff the simulated survivor counts satisfy
    min >= ell and (root op = AND -> min >= l_AND, or UNSAT if l_AND > 2^{d-1};
    dually for OR)."""
    rng = random.Random(seed)
    bad = checks = sat_seen = 0
    for _ in range(trials):
        m, d = rng.choice([2, 3]), rng.choice([2, 3, 4])
        n, half, nleaf = 2 * m, 1 << (d - 1), 1 << d
        tree = HS._random_tree(rng, m, d, True)
        g = rng.randrange(1, (1 << (1 << m)) - 1)
        form = rng.choice(["AND", "OR"])
        S = HS.anchors(g, m, form)
        counts = [sum(1 for v, (c, sv) in HS.simulate_nodes(tree, m, d, side, a).items()
                      if v >= nleaf and sv and ((tree[v] // 2 < m) == (side == "x")))
                  for side in "xy" for a in S]
        lo = min(counts)
        ell = rng.randint(0, max(1, lo))
        l_and, l_or = rng.randint(ell, half + 1), rng.randint(ell, half + 1)
        if rng.random() < 0.5 and ell <= min(lo, half):     # balance: make the relevant bound satisfiable half the time
            if tree[1] == "AND":
                l_and = rng.randint(ell, min(lo, half))
            else:
                l_or = rng.randint(ell, min(lo, half))
        b = l_and if tree[1] == "AND" else l_or
        expect = (ell <= 0 or lo >= ell) and b <= half and lo >= b
        F = eval_tree(tree, n, d)
        pts = sorted(set([a << m for a in S] + list(S)) | set(rng.sample(range(1 << n), 8)))
        cnf, pool = plus_cnf(F, pts, g, m, d, ell, l_and, l_or, form, use_c=False, lex_sb=False)
        with Solver(name="cadical195", bootstrap_with=cnf) as sv:
            got = sv.solve(assumptions=HS._assumptions(pool, tree, d))
        checks += 1
        sat_seen += got
        if got != expect:
            bad += 1
            print("SELFTEST MISMATCH", m, d, form, tree[1], counts, ell, l_and, l_or, expect, got)
    print("selftest (Lemma S+ encoding): %d checks (%d SAT), %d mismatches" % (checks, sat_seen, bad))
    return bad == 0 and 0 < sat_seen < checks


def run_plus(g, m, d, ell, l_and, l_or, form, timeout, seed=0, limit=None):
    n = 2 * m
    F = compose(AND2 if form == "AND" else OR2, 2, g, m)
    rng = random.Random(seed)
    allpts = list(range(1 << n))
    S = HS.anchors(g, m, form, limit)
    pts = set([a << m for a in S] + list(S)) | set(rng.sample(allpts, min(24, len(allpts))))
    t0 = time.time()
    while True:
        cnf, pool = plus_cnf(F, sorted(pts), g, m, d, ell, l_and, l_or, form, limit=limit)
        with Solver(name="cadical195", bootstrap_with=cnf) as sv:
            ok = None
            while ok is None:
                if time.time() - t0 > timeout:
                    return None, sorted(pts), None
                sv.conf_budget(20000)
                ok = sv.solve_limited()
            if not ok:
                return False, sorted(pts), cnf
            tree = decode_tree(sv.get_model(), pool, n, d)
        diff = eval_tree(tree, n, d) ^ F
        if diff == 0:
            return True, sorted(pts), tree
        pts.add(rng.choice([t for t in allpts if (diff >> t) & 1]))


def main():
    path = os.path.join(HERE, "results", "h1_survival_plus.json")
    out = {r["case"]: r for r in json.load(open(path))} if os.path.exists(path) else {}
    cmd = sys.argv[1]
    if cmd == "selftest":
        sys.exit(0 if selftest() else 1)
    timeout = 3600
    certify = "--no-cert" not in sys.argv
    limit = None
    for a in sys.argv[2:]:
        if a.startswith("--timeout="):
            timeout = int(a.split("=")[1])
        if a.startswith("--limit="):
            limit = int(a.split("=")[1])
    names = [a for a in sys.argv[2:] if not a.startswith("--")]
    for name in names:
        fname = name.rsplit("_", 1)[0] if cmd == "run" else name
        g, m, d, ell = FUNCS[fname]
        bkey = "bounds_" + fname
        if bkey not in out:
            t0 = time.time()
            b = root_bounds(g, m, d, ell, timeout=timeout, certify=certify, tag=fname)
            out[bkey] = {"case": bkey, "g_tt": "%x" % g, "m": m, "D": d, "L_le_D": ell, "bounds": b,
                         "seconds": round(time.time() - t0, 1)}
            print(json.dumps(out[bkey]), flush=True)
            with open(path, "w") as fh:
                json.dump([out[k] for k in sorted(out)], fh, indent=1)
        if cmd != "run":
            continue
        b = out[bkey]["bounds"]
        l_and, l_or = b["AND"]["value"], b["OR"]["value"]
        assert l_and is not None and l_or is not None, "root bounds incomplete"
        form = name.rsplit("_", 1)[1]
        t0 = time.time()
        res, pts, extra = run_plus(g, m, d, ell, l_and, l_or, form, timeout, limit=limit)
        rec = {"case": name, "l_AND": l_and, "l_OR": l_or, "anchor_limit": limit, "points": len(pts),
               "result": {False: "UNSAT: D(G) > %d, H1 holds (Lemma S+)" % d,
                          True: "SAT -- H1 FAILS", None: "timeout"}[res],
               "solve_seconds": round(time.time() - t0, 1)}
        if res is False and certify:
            ok, msg, _ = certify_unsat(extra, "plus_" + name, "cadical195")
            rec["certificate"] = {"verified": ok, "checker": msg.splitlines()[0] if msg else ""}
        print(json.dumps(rec), flush=True)
        out[name] = rec
        with open(path, "w") as fh:
            json.dump([out[k] for k in sorted(out)], fh, indent=1)


if __name__ == "__main__":
    main()
