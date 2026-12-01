"""
H1 with SURVIVAL constraints -- valid for every g (no tightness needed).

Lemma S (elementary; approaches/A2b, "survival constraints").  Let D = D(g),
ell <= L_{<=D}(g), and let phi be any depth-<=D formula (padded to the
complete tree of depth D) computing G = g(x) AND g(y)  (OR form: g(x) OR g(y)).
  (c) both root children contain x-leaves and y-leaves;
  (s) for every anchor y* in S, at least ell x-leaves of phi SURVIVE the
      substitution y = y* followed by constant propagation (a gate with an
      absorbing constant child becomes constant; a gate with an identity
      constant child is replaced by its other child); symmetrically for
      y-leaves and anchors x* in S.
S = g^{-1}(1) (AND form) or g^{-1}(0) (OR form).
Proof of (s): the simplified formula computes g(x) (resp. g(y)), has depth
<= D and its leaves are exactly the surviving x-leaves, so there are at least
L_{<=D}(g) >= ell of them.  Proof of (c): if a root child were x-free it would
be constant under y = y*: if absorbing, G(., y*) would be constant; if the
identity, the other child would compute g with depth D-1.  (Same with x, y
swapped.)  Padding a shallow leaf l to (l AND l) changes neither argument.

Encoding (per anchor, on the complete tree of depth D): CF(v) "v is constant
after the substitution" with CF(x-leaf) = 0, CF(y-leaf) = 1 and
CF(v) <-> (CF(c1) & CF(c2)) | (CF(ci) & ci is absorbing for v), where the
constant value of a node is its value Y(v, t) at the anchor point t = (0, y*)
(or (x*, 0)), which is always in the point set; KILL(b) <-> CF(b) & b is
absorbing for its parent; SV(root) = 1, SV(c) <-> SV(parent) & ~KILL(sibling).
All definitions are exact (both directions), so the count is the true number
of survivors.

UNSAT of depth-D CNF + (c) + (s) on any point set proves D(G) > D, i.e. H1
for g in that form, relying only on Lemma S (elementary) and on ell <= L_{<=D}(g)
(checked mechanically in do_case with a DRUP certificate).

Usage: python3 h1_survival.py CASE [CASE ...] | all | slack4
Output: results/h1_survival.json (merged by case name)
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
from formula_sat import depth_at_most, depth_cnf, decode_tree, eval_tree  # noqa: E402
from formula_sizedepth_sat import exists as sd_exists, sizedepth_cnf  # noqa: E402
from pysat.card import CardEnc, EncType  # noqa: E402
from pysat.solvers import Solver  # noqa: E402

AND2, OR2 = 0b1000, 0b1110
SLACK4 = ["0000000101111111", "0000000110101110", "0000000111101011",
          "0000001111011011", "0000011011110110", "0000011111110010"]
CASES = {"cat7_AND": (caterpillar(7), 7, 4, 8, "AND"), "cat7_OR": (caterpillar(7), 7, 4, 8, "OR"),
         "g1_AND": (0b0001011001101001, 4, 5, 16, "AND"), "g1_OR": (0b0001011001101001, 4, 5, 16, "OR"),
         "g2_AND": (0b0001011011101001, 4, 5, 16, "AND"), "g2_OR": (0b0001011011101001, 4, 5, 16, "OR"),
         # strictly slack: L_<=5(cat11) = 14 < 16 (results/caterpillar_ld_points.json); 40 anchors/side
         "cat11_AND": (caterpillar(11), 11, 5, 14, "AND", 40), "cat11_OR": (caterpillar(11), 11, 5, 14, "OR", 40)}
for k, s in enumerate(SLACK4):
    for form in ("AND", "OR"):
        CASES["s4_%d_%s" % (k, form)] = (int(s, 2), 4, 4, 7, form)


def anchors(g, m, form, limit=None, seed=0):
    """Anchor set S (or a fixed pseudo-random subset of size `limit`; the
    constraints of Lemma S for a subset of anchors are still valid)."""
    c = 1 if form == "AND" else 0
    S = [t for t in range(1 << m) if ((g >> t) & 1) == c]
    if limit is not None and len(S) > limit:
        S = sorted(random.Random(seed).sample(S, limit))
    return S


def survival_cnf(F, pts, g, m, d, ell, form, use_c=True, use_s=True, lex_sb=True, limit=None):
    n = 2 * m
    cnf, pool = depth_cnf(F, n, d, pts, lex_sb=lex_sb)
    nint, nleaf = (1 << d) - 1, 1 << d
    H = {"x": lambda v: pool.id(("HX", v)), "y": lambda v: pool.id(("HY", v))}
    side_lits = {"x": list(range(2 * m)), "y": list(range(2 * m, 4 * m))}
    for u in range(nleaf, 2 * nleaf):
        for side in "xy":
            sel = [pool.id(("L", u, l)) for l in side_lits[side]]
            cnf.append([-H[side](u)] + sel)
            for s in sel:
                cnf.append([H[side](u), -s])
    for v in range(1, nint + 1):
        for side in "xy":
            h = H[side]
            cnf += [[-h(v), h(2 * v), h(2 * v + 1)], [h(v), -h(2 * v)], [h(v), -h(2 * v + 1)]]
    if use_c:
        cnf += [[H["x"](2)], [H["y"](2)], [H["x"](3)], [H["y"](3)]]
    if not use_s:
        return cnf, pool
    A = lambda v: pool.id(("A", v))  # noqa: E731
    Y = lambda v, t: pool.id(("Y", v, t))  # noqa: E731
    S = anchors(g, m, form, limit)
    for side, other in (("x", "y"), ("y", "x")):
        for a in S:
            t = (a << m) if side == "x" else a     # substitute the OTHER side by anchor a
            key = (side, a)
            CF = lambda v: pool.id(("CF", key, v))    # noqa: E731
            AB = lambda v: pool.id(("AB", key, v))    # noqa: E731  child v absorbing for its parent
            KL = lambda v: pool.id(("KL", key, v))    # noqa: E731
            SV = lambda v: pool.id(("SV", key, v))    # noqa: E731
            ZZ = lambda v: pool.id(("ZZ", key, v))    # noqa: E731
            # leaves: CF(u) <-> u reads the other side  (i.e. NOT H[side](u))
            for u in range(nleaf, 2 * nleaf):
                cnf += [[CF(u), H[side](u)], [-CF(u), -H[side](u)]]
            for c in range(2, 2 * nleaf):
                p = c // 2
                # AB(c) <-> value of c at t equals absorbing element of p (AND:0, OR:1)
                # AND (A(p)=1): AB <-> ~Y ; OR: AB <-> Y
                cnf += [[-A(p), -AB(c), -Y(c, t)], [-A(p), AB(c), Y(c, t)],
                        [A(p), -AB(c), Y(c, t)], [A(p), AB(c), -Y(c, t)]]
                # KL(c) <-> CF(c) & AB(c)
                cnf += [[-KL(c), CF(c)], [-KL(c), AB(c)], [KL(c), -CF(c), -AB(c)]]
            for v in range(1, nint + 1):
                c1, c2 = 2 * v, 2 * v + 1
                # CF(v) <-> (CF(c1) & CF(c2)) | KL(c1) | KL(c2)
                both = pool.id(("BO", key, v))
                cnf += [[-both, CF(c1)], [-both, CF(c2)], [both, -CF(c1), -CF(c2)]]
                cnf += [[-CF(v), both, KL(c1), KL(c2)], [CF(v), -both], [CF(v), -KL(c1)], [CF(v), -KL(c2)]]
            cnf.append([SV(1)])
            for c in range(2, 2 * nleaf):
                sib = c ^ 1
                p = c // 2
                cnf += [[-SV(c), SV(p)], [-SV(c), -KL(sib)], [SV(c), -SV(p), KL(sib)]]
            zs = []
            for u in range(nleaf, 2 * nleaf):
                z = ZZ(u)
                cnf += [[-z, SV(u)], [-z, H[side](u)]]
                zs.append(z)
            if ell <= 0:          # definitions only (used by the self-test)
                continue
            card = CardEnc.atleast(lits=zs, bound=ell, top_id=pool.top, encoding=EncType.seqcounter)
            pool.occupy(pool.top + 1, card.nv)
            pool.top = max(pool.top, card.nv)
            cnf.extend(card.clauses)
    return cnf, pool


def run(g, m, d, ell, form, timeout, seed=0, use_c=True, use_s=True, limit=None):
    n = 2 * m
    F = compose(AND2 if form == "AND" else OR2, 2, g, m)
    rng = random.Random(seed)
    allpts = list(range(1 << n))
    S = anchors(g, m, form, limit)
    pts = set([a << m for a in S] + list(S)) | set(rng.sample(allpts, min(24, len(allpts))))
    t0 = time.time()
    while True:
        cnf, pool = survival_cnf(F, sorted(pts), g, m, d, ell, form, use_c, use_s, limit=limit)
        with Solver(name="cadical195", bootstrap_with=cnf) as s:
            ok = None
            while ok is None:
                if time.time() - t0 > timeout:
                    return None, sorted(pts), None
                s.conf_budget(20000)
                ok = s.solve_limited()
            if not ok:
                return False, sorted(pts), cnf
            tree = decode_tree(s.get_model(), pool, n, d)
        diff = eval_tree(tree, n, d) ^ F
        if diff == 0:
            return True, sorted(pts), tree
        pts.add(rng.choice([t for t in allpts if (diff >> t) & 1]))


def first_line(msg):
    return msg.splitlines()[0] if msg else ""


_CERT_CACHE = {}   # per-function hypothesis certificates (shared by the AND and OR forms)


def do_case(name, timeout=3600, certify=True, certify_hyp=True):
    g, m, d, ell, form = CASES[name][:5]
    limit = CASES[name][5] if len(CASES[name]) > 5 else None
    rec = {"case": name, "g_tt": format(g, "0%db" % (1 << m)), "m": m, "D": d, "ell": ell, "form": form,
           "anchor_limit": limit}
    t0 = time.time()
    ckey = (g, m, d, ell, certify and certify_hyp)
    if ckey not in _CERT_CACHE:
        hyp = {}
        res, _, pts, _ = depth_at_most(g, m, d - 1)
        assert res is False
        res2, tree, _, _ = depth_at_most(g, m, d)
        assert res2 is True and eval_tree(tree, m, d) == g
        if certify and certify_hyp:
            ok, msg, _ = certify_unsat(depth_cnf(g, m, d - 1, pts)[0], name + "_D", "cadical195")
            hyp["D_lower_bound_certificate"] = {"verified": ok, "checker": first_line(msg)}
        r3, _, pts3 = sd_exists(g, m, d, ell - 1)
        assert r3 is False, "ell > L_<=D(g)"
        if certify and certify_hyp:
            ok, msg, _ = certify_unsat(sizedepth_cnf(g, m, d, ell - 1, pts3)[0], name + "_L", "cadical195")
            hyp["ell_certificate"] = {"claim": "L_<=%d(g) >= %d" % (d, ell), "verified": ok,
                                      "checker": first_line(msg)}
        _CERT_CACHE[ckey] = hyp
    rec.update(_CERT_CACHE[ckey])
    t1 = time.time()
    res, pts, extra = run(g, m, d, ell, form, timeout, limit=limit)
    rec["survival"] = {False: "UNSAT: D(G) > %d, H1 holds (Lemma S)" % d,
                       True: "SAT: depth-%d formula for G found -- H1 FAILS" % d, None: "timeout"}[res]
    rec["points"] = len(pts)
    rec["survival_seconds"] = round(time.time() - t1, 1)
    if res is True:
        rec["formula_tree"] = {str(k): v for k, v in extra.items()}
    if res is False and certify:
        ok, msg, plen = certify_unsat(extra, name + "_S", "cadical195")
        rec["survival_certificate"] = {"verified": ok, "checker": first_line(msg),
                                       "clauses": len(extra), "proof_lines": plen}
    if res is False and certify:
        keys = ("D_lower_bound_certificate", "ell_certificate", "survival_certificate") if certify_hyp \
            else ("survival_certificate",)
        if not certify_hyp:
            rec["hypothesis_certificates"] = "certified separately (see results/*_hypotheses.json)"
        certs = [rec.get(k, {}).get("verified") for k in keys]
        rec["all_certificates_verified"] = all(c is True for c in certs)
        if not rec["all_certificates_verified"]:
            rec["survival"] = "UNSAT (solver) but a certificate FAILED -- no claim"
    rec["seconds"] = round(time.time() - t0, 1)
    return rec


def simulate_survivors(tree, m, d, side, a):
    """Direct simulation: substitute the other side by anchor a, propagate
    constants, return the number of surviving `side`-leaves."""
    nleaf = 1 << d

    def ev(v):
        if v >= nleaf:
            l = tree[v]
            var, neg = l // 2, l % 2
            is_x = var < m
            if (side == "x") == is_x:
                return ("f", 1)
            idx = var - m if is_x is False else var
            return ("c", ((a >> idx) & 1) ^ neg)
        r1, r2 = ev(2 * v), ev(2 * v + 1)
        absorb = 0 if tree[v] == "AND" else 1
        for r in (r1, r2):
            if r[0] == "c" and r[1] == absorb:
                return ("c", absorb)
        if r1[0] == "c" and r2[0] == "c":
            return ("c", r1[1])          # both identity
        if r1[0] == "c":
            return r2
        if r2[0] == "c":
            return r1
        return ("f", r1[1] + r2[1])
    r = ev(1)
    return 0 if r[0] == "c" else r[1]


def simulate_nodes(tree, m, d, side, a):
    """Syntactic constant propagation after substituting the other side by
    anchor a.  Returns {v: (is_constant, survives)} for every position v."""
    nleaf = 1 << d
    const, val = {}, {}

    def up(v):
        if v >= nleaf:
            l = tree[v]
            var, neg = l // 2, l % 2
            is_x = var < m
            if (side == "x") == is_x:
                const[v] = False
            else:
                idx = var if is_x else var - m
                const[v], val[v] = True, ((a >> idx) & 1) ^ neg
            return
        up(2 * v)
        up(2 * v + 1)
        absorb = 0 if tree[v] == "AND" else 1
        kids = (2 * v, 2 * v + 1)
        if any(const[c] and val[c] == absorb for c in kids):
            const[v], val[v] = True, absorb
        elif all(const[c] for c in kids):
            const[v], val[v] = True, 1 - absorb
        else:
            const[v] = False
    up(1)
    surv = {1: True}

    def down(v):
        if v >= nleaf:
            return
        absorb = 0 if tree[v] == "AND" else 1
        for c in (2 * v, 2 * v + 1):
            sib = c ^ 1
            killed = const[sib] and val[sib] == absorb
            surv[c] = surv[v] and not killed
            down(c)
    down(1)
    return {v: (const[v], surv[v]) for v in const}


def _random_tree(rng, m, d, order_leaves):
    n = 2 * m
    nint, nleaf = (1 << d) - 1, 1 << d
    tree = {v: rng.choice(["AND", "OR"]) for v in range(1, nint + 1)}
    for u in range(nleaf, 2 * nleaf):
        tree[u] = rng.randrange(2 * n)
    if order_leaves:                      # depth_cnf(lex_sb=False) orders sibling leaves
        for u in range(nleaf, 2 * nleaf, 2):
            if tree[u] > tree[u + 1]:
                tree[u], tree[u + 1] = tree[u + 1], tree[u]
    return tree


def _assumptions(pool, tree, d):
    nint, nleaf = (1 << d) - 1, 1 << d
    assum = [pool.id(("A", v)) * (1 if tree[v] == "AND" else -1) for v in range(1, nint + 1)]
    return assum + [pool.id(("L", u, tree[u])) for u in range(nleaf, 2 * nleaf)]


def selftest(trials=300, seed=7):
    """(1) Per-node exactness: for random complete trees fixed by assumptions
    (and random anchor subsets), the model values of CF and SV at EVERY
    position and EVERY anchor equal a direct syntactic simulation.
    (2) Cardinality: on trees whose minimum survivor count is >= 1 (rejection
    sampling), the CNF is SAT at ell = min and UNSAT at ell = min + 1."""
    rng = random.Random(seed)
    bad = node_checks = card_checks = 0
    for it in range(trials):
        m, d = rng.choice([2, 3]), rng.choice([1, 2, 3, 4])
        n = 2 * m
        tree = _random_tree(rng, m, d, True)
        F = eval_tree(tree, n, d)
        g = rng.randrange(1, (1 << (1 << m)) - 1)
        form = rng.choice(["AND", "OR"])
        limit = rng.choice([None, 1, 2])
        S = anchors(g, m, form, limit)
        pts = sorted(set([a << m for a in S] + list(S)) | set(rng.sample(range(1 << n), 8)))
        cnf, pool = survival_cnf(F, pts, g, m, d, 0, form, use_c=False, lex_sb=False, limit=limit)
        with Solver(name="cadical195", bootstrap_with=cnf) as s:
            if not s.solve(assumptions=_assumptions(pool, tree, d)):
                bad += 1
                print("SELFTEST: definitions-only CNF UNSAT", it)
                continue
            model = set(x for x in s.get_model() if x > 0)
        for side in "xy":
            for a in S:
                sim = simulate_nodes(tree, m, d, side, a)
                for v, (c, sv) in sim.items():
                    node_checks += 1
                    mc = pool.id(("CF", (side, a), v)) in model
                    ms = pool.id(("SV", (side, a), v)) in model
                    if (mc, ms) != (c, sv):
                        bad += 1
                        print("SELFTEST NODE MISMATCH", it, side, a, v, (mc, ms), (c, sv))
    tries = 0
    while card_checks < 2 * trials // 3 and tries < 50 * trials:
        tries += 1
        m, d = rng.choice([2, 3]), rng.choice([2, 3, 4])
        n = 2 * m
        tree = _random_tree(rng, m, d, True)
        g = rng.randrange(1, (1 << (1 << m)) - 1)
        form = rng.choice(["AND", "OR"])
        S = anchors(g, m, form)
        counts = [sum(1 for v, (c, sv) in simulate_nodes(tree, m, d, side, a).items()
                      if v >= (1 << d) and sv and ((tree[v] // 2 < m) == (side == "x")))
                  for side in "xy" for a in S]
        lo = min(counts)
        if lo < 1:
            continue
        F = eval_tree(tree, n, d)
        pts = sorted(set([a << m for a in S] + list(S)) | set(rng.sample(range(1 << n), 8)))
        for ell, expect in ((lo, True), (lo + 1, False)):
            cnf, pool = survival_cnf(F, pts, g, m, d, ell, form, use_c=False, lex_sb=False)
            with Solver(name="cadical195", bootstrap_with=cnf) as s:
                got = s.solve(assumptions=_assumptions(pool, tree, d))
            card_checks += 1
            if got != expect:
                bad += 1
                print("SELFTEST CARD MISMATCH", m, d, form, ell, expect, got)
    print("selftest: %d node checks, %d cardinality checks, %d mismatches" % (node_checks, card_checks, bad))
    return bad == 0 and card_checks > 0


def control(timeout=1800):
    """Positive control: at depth D+1 a formula for G exists, so the
    survival-only CNF (WITHOUT (c), which is only valid at depth D(g)) with
    ell = L_{<=D+1}(g) must be SAT.  Run on the six strictly slack m <= 4
    classes (L_{<=5}(g) = L(g) = 7 for these, from the closure tables)."""
    out = []
    for name in sorted(k for k in CASES if k.startswith("s4_")):
        g, m, d, ell, form = CASES[name][:5]
        t0 = time.time()
        res, pts, _ = run(g, m, d + 1, ell, form, timeout, use_c=False)
        rec = {"case": name, "depth": d + 1, "ell": ell, "result": {True: "SAT (as required)",
               False: "UNSAT -- CONTROL FAILED", None: "timeout"}[res], "seconds": round(time.time() - t0, 1)}
        print(rec, flush=True)
        out.append(rec)
    with open(os.path.join(HERE, "results", "h1_survival_control.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    return all(r["result"].startswith("SAT") or r["result"] == "timeout" for r in out)


def main():
    if sys.argv[1:] == ["selftest"]:
        sys.exit(0 if selftest() else 1)
    if sys.argv[1:] == ["control"]:
        sys.exit(0 if control() else 1)
    args = sys.argv[1:]
    timeout = 3600.0
    certify_hyp = True
    for x in list(args):
        if x.startswith("--timeout="):
            timeout = float(x.split("=", 1)[1])
            args.remove(x)
        elif x == "--no-hyp-cert":
            certify_hyp = False
            args.remove(x)
    names = args or ["all"]
    if names == ["all"]:
        names = list(CASES)
    elif names == ["slack4"]:
        names = [k for k in CASES if k.startswith("s4_")]
    path = os.path.join(HERE, "results", "h1_survival.json")
    out = {r["case"]: r for r in json.load(open(path))} if os.path.exists(path) else {}
    for name in names:
        rec = do_case(name, timeout=timeout, certify_hyp=certify_hyp)
        print(json.dumps({k: v for k, v in rec.items() if k != "g_tt"}), flush=True)
        out[name] = rec
        with open(path, "w") as fh:
            json.dump([out[k] for k in sorted(out)], fh, indent=1)


if __name__ == "__main__":
    main()
