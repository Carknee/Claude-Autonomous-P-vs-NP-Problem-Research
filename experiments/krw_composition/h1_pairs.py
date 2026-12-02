"""
H1' -- the two-function generalisation of H1 (approaches/A2b, "H1'"):

  for Boolean functions f (on x, mf variables) and g (on y, mg variables, disjoint)
  with D(f) = D(g) = D:      D(f(x) AND g(y)) = D(f(x) OR g(y)) = D + 1 ?

H1 is the special case g = f.  Output negation maps the AND form of (f, g) to
the OR form of (NOT f, NOT g), so over NPN class representatives f, g it is
enough to test the four instances AND(f, g), AND(f, NOT g), OR(f, g),
OR(f, NOT g) (input negations and permutations of f and of g separately do not
change any depth).

Lemma S carries over verbatim (proofs in A2b; restated for two functions):
let G = f(x) op g(y), c = 1 for AND and 0 for OR, and let phi be a depth-D
formula for G.
  (c) both root children of phi contain x-leaves and y-leaves.  [Root AND,
      AND form: if child 1 reads no y, fix x* in f^{-1}(1); then child 2
      computes g with depth D-1 < D(g).  Root OR, AND form: a child reading no
      y is <= f(x) AND g(y) for every y, so it is 0, and the other child is a
      depth-(D-1) formula for G, hence (restricting y) for f.  Dually for OR
      and with x, y swapped.  This uses D(f) = D(g) = D.]
  (s) for every anchor b in g^{-1}(c), substituting y = b turns phi into a
      depth-<=D formula for f, so after constant propagation at least
      L_{<=D}(f) x-leaves survive; symmetrically, for every a in f^{-1}(c),
      at least L_{<=D}(g) y-leaves survive substitution x = a.
So UNSAT of "depth-D CNF + (c) + (s)" proves D(G) > D, i.e. H1' for (f, g, op).
Counting alone (Lemma 1' analogue) already gives it if
L_{<=D}(f) + L_{<=D}(g) > 2^D.

The CNF generator pairs_cnf() mirrors h1_survival.survival_cnf() line by line;
with f = g it produces the identical clause list (checked by `selftest`).

Usage: python3 h1_pairs.py selftest
       python3 h1_pairs.py run CLASSFILE D SHARD NSHARDS [--timeout=S]
       python3 h1_pairs.py cross FILE_A FILE_B D SHARD NSHARDS [--timeout=S]   (all f in A x g in B)
       python3 h1_pairs.py sample CLASSFILE D COUNT SEED SHARD NSHARDS [--timeout=S]  (random pairs f != g)
           CLASSFILE lines: "<tt hex> <m> <L_<=D>"  (all with D(f) = D)
Output: results/h1_pairs_<base>_shard<k>.json
"""
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
sys.path.insert(0, HERE)
from boolfn import compose_general  # noqa: E402
from certify import certify_unsat  # noqa: E402
from formula_sat import depth_cnf, decode_tree, eval_tree  # noqa: E402
from pysat.card import CardEnc, EncType  # noqa: E402
from pysat.solvers import Solver  # noqa: E402

AND2, OR2 = 0b1000, 0b1110


def anchor_set(h, m, form):
    c = 1 if form == "AND" else 0
    return [t for t in range(1 << m) if ((h >> t) & 1) == c]


def pairs_cnf(F, pts, f, mf, lf, g, mg, lg, d, form, use_c=True, lex_sb=True, anchors=None):
    """Depth-d CNF for F = f(x) op g(y) (x = low mf bits) plus Lemma S (c), (s).
    anchors=(B, A) overrides the anchor sets: B = y-values substituted for the
    x-side survival, A = x-values substituted for the y-side survival (used by
    h2_xor.py, where every value is an anchor)."""
    n = mf + mg
    cnf, pool = depth_cnf(F, n, d, pts, lex_sb=lex_sb)
    nint, nleaf = (1 << d) - 1, 1 << d
    H = {"x": lambda v: pool.id(("HX", v)), "y": lambda v: pool.id(("HY", v))}
    side_lits = {"x": list(range(2 * mf)), "y": list(range(2 * mf, 2 * n))}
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
    A = lambda v: pool.id(("A", v))  # noqa: E731
    Y = lambda v, t: pool.id(("Y", v, t))  # noqa: E731
    # side x: substitute y = b for b in g^{-1}(c), need >= lf surviving x-leaves
    # side y: substitute x = a for a in f^{-1}(c), need >= lg surviving y-leaves
    if anchors is None:
        anchors = (anchor_set(g, mg, form), anchor_set(f, mf, form))
    plan = (("x", anchors[0], lambda b: b << mf, lf),
            ("y", anchors[1], lambda a: a, lg))
    for side, S, point, ell in plan:
        for a in S:
            t = point(a)
            key = (side, a)
            CF = lambda v: pool.id(("CF", key, v))    # noqa: E731
            AB = lambda v: pool.id(("AB", key, v))    # noqa: E731
            KL = lambda v: pool.id(("KL", key, v))    # noqa: E731
            SV = lambda v: pool.id(("SV", key, v))    # noqa: E731
            ZZ = lambda v: pool.id(("ZZ", key, v))    # noqa: E731
            for u in range(nleaf, 2 * nleaf):
                cnf += [[CF(u), H[side](u)], [-CF(u), -H[side](u)]]
            for c in range(2, 2 * nleaf):
                p = c // 2
                cnf += [[-A(p), -AB(c), -Y(c, t)], [-A(p), AB(c), Y(c, t)],
                        [A(p), -AB(c), Y(c, t)], [A(p), AB(c), -Y(c, t)]]
                cnf += [[-KL(c), CF(c)], [-KL(c), AB(c)], [KL(c), -CF(c), -AB(c)]]
            for v in range(1, nint + 1):
                c1, c2 = 2 * v, 2 * v + 1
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
            if ell <= 0:
                continue
            card = CardEnc.atleast(lits=zs, bound=ell, top_id=pool.top, encoding=EncType.seqcounter)
            pool.occupy(pool.top + 1, card.nv)
            pool.top = max(pool.top, card.nv)
            cnf.extend(card.clauses)
    return cnf, pool


def run_pair(f, mf, lf, g, mg, lg, d, form, timeout, seed=0):
    n = mf + mg
    F = compose_general(AND2 if form == "AND" else OR2, [(f, mf), (g, mg)])
    rng = random.Random(seed)
    allpts = list(range(1 << n))
    pts = set([b << mf for b in anchor_set(g, mg, form)] + anchor_set(f, mf, form))
    pts |= set(rng.sample(allpts, min(24, len(allpts))))
    t0 = time.time()
    while True:
        cnf, pool = pairs_cnf(F, sorted(pts), f, mf, lf, g, mg, lg, d, form)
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


def selftest():
    """pairs_cnf with f = g must equal h1_survival.survival_cnf clause for clause."""
    import h1_survival as HS
    from boolfn import compose
    from caterpillar_h1 import caterpillar
    rng = random.Random(3)
    cases = [(caterpillar(7), 7, 4, 7), (0b0001011001101001, 4, 5, 16), (caterpillar(5), 5, 3, 4)]
    nchk = 0
    for g, m, d, ell in cases:
        for form in ("AND", "OR"):
            F = compose(AND2 if form == "AND" else OR2, 2, g, m)
            assert F == compose_general(AND2 if form == "AND" else OR2, [(g, m), (g, m)])
            S = anchor_set(g, m, form)
            pts = sorted(set([a << m for a in S] + S) | set(rng.sample(range(1 << (2 * m)), 20)))
            c1, p1 = HS.survival_cnf(F, pts, g, m, d, ell, form)
            c2, p2 = pairs_cnf(F, pts, g, m, ell, g, m, ell, d, form)
            assert c1 == c2 and p1.top == p2.top, "pairs_cnf differs from survival_cnf"
            nchk += 1
    print("selftest: pairs_cnf == survival_cnf on %d (g, form) cases" % nchk)
    # Asymmetric control (f != g, mf != mg): at depth D+1, with (c) off and
    # ell = L_{<=D+1}, the constraints are valid for the optimal formula of G
    # (D(G) <= D+1), so the CNF must be SAT and decode to a correct formula.
    # A swapped anchor set or literal block would typically make it UNSAT.
    from formula_sizedepth_sat import min_leaves
    MAJ3 = 0b11101000
    cat4 = caterpillar(4)
    x0_or_and3 = sum(1 << t for t in range(16) if (t & 1) or (t >> 1) == 7)
    nctl = 0
    for (f, mf), (g, mg) in (((MAJ3, 3), (cat4, 4)), ((cat4, 4), (MAJ3, 3)), ((MAJ3, 3), (x0_or_and3, 4))):
        d = 4
        lf, lg = min_leaves(f, mf, d, 1, 16)[0], min_leaves(g, mg, d, 1, 16)[0]
        assert lf and lg
        for form in ("AND", "OR"):
            for gg in (g, ((1 << (1 << mg)) - 1) ^ g):
                F = compose_general(AND2 if form == "AND" else OR2, [(f, mf), (gg, mg)])
                n = mf + mg
                pts = sorted(set([b << mf for b in anchor_set(gg, mg, form)] + anchor_set(f, mf, form)))
                while True:
                    cnf, pool = pairs_cnf(F, pts, f, mf, lf, gg, mg, lg, d, form, use_c=False)
                    with Solver(name="cadical195", bootstrap_with=cnf) as sv:
                        assert sv.solve(), "control UNSAT: encoding too strong (f=%x g=%x %s)" % (f, gg, form)
                        tree = decode_tree(sv.get_model(), pool, n, d)
                    diff = eval_tree(tree, n, d) ^ F
                    if diff == 0:
                        break
                    pts = sorted(set(pts) | {next(t for t in range(1 << n) if (diff >> t) & 1)})
                nctl += 1
    print("selftest: asymmetric depth-(D+1) controls SAT with a verified formula: %d" % nctl)
    return nchk + nctl


def load_classes(path):
    out = []
    for line in open(path):
        if line.strip() and not line.startswith("#"):
            h, m, ell = line.split()[:3]
            out.append((int(h, 16), int(m), int(ell)))
    return out


def instances(classes, D):
    """Unordered pairs {f, g} (f <= g by index, diagonal included) x 4 forms,
    skipping pairs settled by counting (lf + lg > 2^D) and AND(f, f), OR(f, f)
    (plain H1, done elsewhere)."""
    res = []
    for i, (f, mf, lf) in enumerate(classes):
        for j in range(i, len(classes)):
            g, mg, lg = classes[j]
            if lf + lg > (1 << D):
                continue
            gneg = ((1 << (1 << mg)) - 1) ^ g
            for form in ("AND", "OR"):
                for neg in (False, True):
                    if i == j and not neg:
                        continue
                    res.append(("%d_%d_%s%s" % (i, j, form, "_negg" if neg else ""),
                                (f, mf, lf, gneg if neg else g, mg, lg, form)))
    return res


def instances_cross(A, B, D, lmax_a=None):
    """All pairs (f in A, g in B) with lf + lg <= 2^D, x 4 forms."""
    res = []
    for i, (f, mf, lf) in enumerate(A):
        for j, (g, mg, lg) in enumerate(B):
            if lf + lg > (1 << D):
                continue
            gneg = ((1 << (1 << mg)) - 1) ^ g
            for form in ("AND", "OR"):
                for neg in (False, True):
                    res.append(("x%d_%d_%s%s" % (i, j, form, "_negg" if neg else ""),
                                (f, mf, lf, gneg if neg else g, mg, lg, form)))
    return res


def main():
    if sys.argv[1:2] == ["selftest"]:
        selftest()
        return
    assert sys.argv[1] in ("run", "cross", "sample")
    if sys.argv[1] == "sample":         # sample FILE D COUNT SEED SHARD NSHARDS : random unordered pairs f != g
        path, D, count, seed = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
        shard, nsh = int(sys.argv[6]), int(sys.argv[7])
        rest = sys.argv[8:]
        cl = load_classes(path)
        rng = random.Random(seed)
        inst, seen_pairs = [], set()
        while len(seen_pairs) < count:
            i, j = sorted(rng.sample(range(len(cl)), 2))
            if (i, j) in seen_pairs or cl[i][2] + cl[j][2] > (1 << D):
                continue
            seen_pairs.add((i, j))
            (f, mf, lf), (g, mg, lg) = cl[i], cl[j]
            gneg = ((1 << (1 << mg)) - 1) ^ g
            for form in ("AND", "OR"):
                for neg in (False, True):
                    inst.append(("s%d_%d_%s%s" % (i, j, form, "_negg" if neg else ""),
                                 (f, mf, lf, gneg if neg else g, mg, lg, form)))
        base = "%s_sample%d_seed%d" % (os.path.splitext(os.path.basename(path))[0], count, seed)
    elif sys.argv[1] == "cross":          # cross FILE_A FILE_B D SHARD NSHARDS
        pa, pb = sys.argv[2], sys.argv[3]
        D, shard, nsh = int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
        rest = sys.argv[7:]
        inst = instances_cross(load_classes(pa), load_classes(pb), D)
        base = "%s_x_%s" % (os.path.splitext(os.path.basename(pa))[0], os.path.splitext(os.path.basename(pb))[0])
        path = pa
    else:
        path, D, shard, nsh = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
        rest = sys.argv[6:]
        inst = instances(load_classes(path), D)
        base = os.path.splitext(os.path.basename(path))[0]
    timeout = 1800
    for a in rest:
        if a.startswith("--timeout="):
            timeout = int(a.split("=")[1])
    classes = None
    out_path = os.path.join(HERE, "results", "h1_pairs_%s_shard%d.json" % (base, shard))
    done = {r["key"]: r for r in json.load(open(out_path))} if os.path.exists(out_path) else {}
    print("instances %d (shard %d/%d)" % (len(inst), shard, nsh), flush=True)
    for idx, (key, (f, mf, lf, g, mg, lg, form)) in enumerate(inst):
        if idx % nsh != shard or key in done:
            continue
        t0 = time.time()
        res, pts, extra = run_pair(f, mf, lf, g, mg, lg, D, form, timeout)
        rec = {"key": key, "f": "%x" % f, "mf": mf, "lf": lf, "g": "%x" % g, "mg": mg, "lg": lg, "D": D,
               "form": form, "points": len(pts),
               "result": {False: "UNSAT: D(G) > %d, H1' holds (Lemma S)" % D,
                          True: "SAT: depth-%d formula for G -- H1' FAILS" % D, None: "timeout"}[res]}
        if res is False:
            ok, msg, _ = certify_unsat(extra, "pr_" + key, "cadical195")
            rec["certificate"] = {"verified": ok, "checker": msg.splitlines()[0] if msg else ""}
        elif res is True:
            rec["formula"] = repr(extra)
        rec["seconds"] = round(time.time() - t0, 1)
        print(json.dumps(rec), flush=True)
        done[key] = rec
        with open(out_path, "w") as fh:
            json.dump([done[k] for k in sorted(done)], fh, indent=1)


if __name__ == "__main__":
    main()
