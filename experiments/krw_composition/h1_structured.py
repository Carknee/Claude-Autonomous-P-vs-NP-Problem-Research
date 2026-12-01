"""
H1 via the structural conditions of Lemma T' (the depth-tight version of
Lemma T; see approaches/A2b_H1_and_of_two_copies.md), for general g.

Lemma T' hypotheses for g with D = D(g):   L_{<=D}(g) >= 2^{D-1}.
(If L_{<=D}(g) > 2^{D-1}, Lemma 1' already gives H1; so effectively
L_{<=D}(g) = 2^{D-1}.)  Under them, any depth-D formula phi computing
G = g(x) AND g(y) (OR form: g(x) OR g(y)) satisfies:
  (a) phi is the complete tree of depth D with exactly 2^{D-1} x-leaves and
      2^{D-1} y-leaves;
  (b) root gate AND (OR form: OR);
  (c) both root children contain x-leaves and y-leaves;
  (d) no absorption: for every gate p with children A, B where A contains an
      x-leaf and B contains none, B evaluates to the identity of p (1 for AND,
      0 for OR) at every point (0, y*) with y* in S; symmetrically with x, y
      swapped.  S = g^{-1}(1) (AND form) or g^{-1}(0) (OR form).
So UNSAT of the depth-D CNF plus (a)-(d) on any point set proves D(G) > D,
i.e. H1 for g in that form -- CONDITIONAL on the (human, AI-reviewed, not
machine-checked) proof of Lemma T'.

For each case this script also checks the hypotheses mechanically:
  * D(g) >= D:  "no depth-(D-1) formula" CNF is UNSAT (DRUP-certified);
  * D(g) <= D:  an explicit depth-D formula, checked on all inputs;
  * L_{<=D}(g) >= 2^{D-1}:  "depth <= D and <= 2^{D-1}-1 leaves" is UNSAT
    (DRUP-certified; tools/formula_sizedepth_sat.py);
and DRUP-certifies the structured UNSAT.  All certificates are checked by
tools/drup_check (independent strict RUP checker).

Usage: python3 h1_structured.py CASE [CASE ...]      (CASE names below; 'all')
Output: results/h1_structured.json (merged by case name)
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

CASES = {
    "cat7_AND": (caterpillar(7), 7, 4, "AND"),
    "cat7_OR": (caterpillar(7), 7, 4, "OR"),
    "cat8_AND": (caterpillar(8), 8, 4, "AND"),   # expected: Lemma 1' applies (L_<=4 >= 9)
    "g1_AND": (0b0001011001101001, 4, 5, "AND"),
    "g2_AND": (0b0001011011101001, 4, 5, "AND"),
    "g2_OR": (0b0001011011101001, 4, 5, "OR"),
}


def anchors(g, m, form):
    c = 1 if form == "AND" else 0
    return [t for t in range(1 << m) if ((g >> t) & 1) == c]


def structured_cnf(F, pts, g, m, d, form):
    n = 2 * m
    cnf, pool = depth_cnf(F, n, d, pts, lex_sb=True)
    nint, nleaf = (1 << d) - 1, 1 << d
    HX = lambda v: pool.id(("HX", v))  # noqa: E731
    HY = lambda v: pool.id(("HY", v))  # noqa: E731
    xl = list(range(2 * m))           # literal indices of x-variables
    yl = list(range(2 * m, 4 * m))    # ... of y-variables
    for u in range(nleaf, 2 * nleaf):
        for H, lits in ((HX, xl), (HY, yl)):
            sel = [pool.id(("L", u, l)) for l in lits]
            cnf.append([-H(u)] + sel)
            for s in sel:
                cnf.append([H(u), -s])
    for v in range(1, nint + 1):
        for H in (HX, HY):
            cnf += [[-H(v), H(2 * v), H(2 * v + 1)], [H(v), -H(2 * v)], [H(v), -H(2 * v + 1)]]
    ind = [HX(u) for u in range(nleaf, 2 * nleaf)]                                   # (a)
    card = CardEnc.equals(lits=ind, bound=nleaf // 2, top_id=pool.top, encoding=EncType.seqcounter)
    pool.occupy(pool.top + 1, card.nv)     # reserve the encoder's auxiliary variables
    pool.top = max(pool.top, card.nv)
    cnf.extend(card.clauses)
    A = lambda v: pool.id(("A", v))  # noqa: E731
    S = anchors(g, m, form)
    ptset = set(pts)
    assert all((ys << m) in ptset and ys in ptset for ys in S), "anchor points must be in the point set"
    cnf.append([A(1)] if form == "AND" else [-A(1)])                                 # (b)
    cnf += [[HX(2)], [HY(2)], [HX(3)], [HY(3)]]                                      # (c)
    Y = lambda v, t: pool.id(("Y", v, t))  # noqa: E731
    for v in range(1, nint + 1):                                                     # (d)
        for (a_, b_) in ((2 * v, 2 * v + 1), (2 * v + 1, 2 * v)):
            for ys in S:
                yb = Y(b_, ys << m)
                cnf.append([-HX(a_), HX(b_), -A(v), yb])
                cnf.append([-HX(a_), HX(b_), A(v), -yb])
            for xs in S:
                yb = Y(b_, xs)
                cnf.append([-HY(a_), HY(b_), -A(v), yb])
                cnf.append([-HY(a_), HY(b_), A(v), -yb])
    return cnf, pool


def run_structured(g, m, d, form, timeout, seed=0):
    n = 2 * m
    F = compose(AND2 if form == "AND" else OR2, 2, g, m)
    rng = random.Random(seed)
    allpts = list(range(1 << n))
    S = anchors(g, m, form)
    pts = set([ys << m for ys in S] + list(S)) | set(rng.sample(allpts, min(24, len(allpts))))
    t0 = time.time()
    while True:
        cnf, pool = structured_cnf(F, sorted(pts), g, m, d, form)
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


def do_case(name, timeout=3600):
    g, m, d, form = CASES[name]
    rec = {"case": name, "g_tt": format(g, "0%db" % (1 << m)), "m": m, "D": d, "form": form}
    t0 = time.time()
    # hypothesis 1: D(g) >= d (certified) and D(g) <= d (explicit formula)
    res, _, pts, _ = depth_at_most(g, m, d - 1, lex_sb=False)
    assert res is False, "D(g) <= d-1: wrong D"
    ok, msg, _ = certify_unsat(depth_cnf(g, m, d - 1, pts)[0], name + "_Dlb", "cadical195")
    rec["D_lower_bound_certificate"] = {"verified": ok, "checker": first_line(msg), "points": len(pts)}
    res, tree, _, _ = depth_at_most(g, m, d)
    assert res is True and eval_tree(tree, m, d) == g
    rec["D_upper_bound"] = "explicit depth-%d formula verified on all inputs" % d
    # hypothesis 2: L_{<=d}(g) >= 2^{d-1}  (UNSAT with 2^{d-1}-1 leaves)
    s = 2 ** (d - 1) - 1
    res, _, pts = sd_exists(g, m, d, s)
    assert res is False, "L_<=d(g) <= 2^(d-1)-1: Lemma T' hypothesis fails"
    ok2, msg2, _ = certify_unsat(sizedepth_cnf(g, m, d, s, pts)[0], name + "_Llb", "cadical195")
    rec["L_lower_bound_certificate"] = {"claim": "L_<=%d(g) >= %d" % (d, s + 1), "verified": ok2,
                                        "checker": first_line(msg2), "points": len(pts)}
    # is L_{<=d}(g) > 2^{d-1}?  (then Lemma 1' suffices, no Lemma T' needed)
    res3, _, pts3 = sd_exists(g, m, d, s + 1)
    rec["L_le_d_equals_2^(d-1)"] = bool(res3)
    if res3 is False:
        ok4, msg4, _ = certify_unsat(sizedepth_cnf(g, m, d, s + 1, pts3)[0], name + "_Llb2", "cadical195")
        rec["L_lower_bound_certificate_2"] = {"claim": "L_<=%d(g) >= %d" % (d, s + 2), "verified": ok4,
                                              "checker": first_line(msg4), "points": len(pts3)}
        rec["conclusion"] = ("L_<=D(g) > 2^(D-1): H1 holds in BOTH forms by Lemma 1' "
                             "(no Lemma T' needed)") if ok4 else "certificate failed"
        rec["seconds"] = round(time.time() - t0, 1)
        return rec
    # structured refutation
    t1 = time.time()
    res, pts, extra = run_structured(g, m, d, form, timeout)
    rec["structured"] = {False: "UNSAT: D(G) > %d, H1 holds (given Lemma T')" % d,
                         True: "SAT: a depth-%d formula for G satisfies (a)-(d) -- H1 FAILS" % d,
                         None: "timeout"}[res]
    rec["structured_points"] = len(pts)
    rec["structured_seconds"] = round(time.time() - t1, 1)
    if res is False:
        ok3, msg3, plen = certify_unsat(extra, name + "_struct", "cadical195")
        rec["structured_certificate"] = {"verified": ok3, "checker": first_line(msg3),
                                         "clauses": len(extra), "proof_lines": plen}
        certs = [rec["D_lower_bound_certificate"]["verified"], rec["L_lower_bound_certificate"]["verified"], ok3]
        rec["all_certificates_verified"] = all(c is True for c in certs)
        if not rec["all_certificates_verified"]:
            rec["structured"] = "UNSAT (solver) but a certificate FAILED -- no claim"
    rec["seconds"] = round(time.time() - t0, 1)
    return rec


def main():
    names = sys.argv[1:] or ["all"]
    if names == ["all"]:
        names = list(CASES)
    path = os.path.join(HERE, "results", "h1_structured.json")
    out = {r["case"]: r for r in json.load(open(path))} if os.path.exists(path) else {}
    for name in names:
        rec = do_case(name)
        print(json.dumps(rec), flush=True)
        out[name] = rec
        with open(path, "w") as fh:
            json.dump([out[k] for k in sorted(out)], fh, indent=1)


if __name__ == "__main__":
    main()
