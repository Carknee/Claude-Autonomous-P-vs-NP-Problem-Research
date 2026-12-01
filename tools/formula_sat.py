"""
formula_sat.py -- exact De Morgan formula DEPTH via SAT (with CEGAR).

Model
-----
De Morgan formulas: binary AND / OR gates, leaves are literals x_i or NOT x_i.
D(f) = minimum depth of a De Morgan formula computing f (constants are never
needed for non-constant f: they can be simplified away without increasing depth).

Encoding of "D(f) <= d"
-----------------------
Any formula of depth <= d can be padded to a *complete* binary tree of depth
exactly d by replacing a shallow leaf l with (l AND l).  So D(f) <= d iff there
is a labelling of the complete binary tree of depth d (internal nodes: AND/OR,
leaves: one of 2n literals) computing f.  Nodes use heap numbering 1..2^(d+1)-1.

Symmetry breaking: for two sibling leaves, literal index(left) <= index(right)
(sound: AND and OR are commutative).

CEGAR for lower bounds: "no complete tree of depth d agrees with f on a subset
P of inputs" already implies D(f) > d.  We start from a small random P, and
whenever the solver finds a candidate tree we check it on all 2^n inputs and
add a disagreeing input to P.  UNSAT answers on (f, d, P) are therefore valid
lower-bound witnesses; SAT answers are only accepted after full verification.
"""
import random
import time

from pysat.formula import IDPool
from pysat.solvers import Solver

from boolfn import essential_vars


def depth_cnf(f, n, d, points, lex_sb=False):
    """CNF for 'some complete depth-d tree agrees with f on `points`'.

    lex_sb=False: sibling-LEAF symmetry breaking (literal index left <= right).
    lex_sb=True : at EVERY internal node v, the value vector of the left child
        on the (sorted) point set is lexicographically <= that of the right
        child.  Sound: children can be swapped independently at every node
        without changing any node's function, and the condition at v depends
        only on the two child functions, so every formula has an orientation
        satisfying all conditions at once.  (The leaf-literal rule is then
        omitted, since the two rules could conflict.)
    """
    pool = IDPool()
    cl = []
    nint = (1 << d) - 1
    nleaf = 1 << d
    lits = list(range(2 * n))  # 2i -> x_i, 2i+1 -> NOT x_i

    def Y(v, t):
        return pool.id(("Y", v, t))

    def A(v):
        return pool.id(("A", v))

    def L(u, l):
        return pool.id(("L", u, l))

    for u in range(nleaf, 2 * nleaf):
        sel = [L(u, l) for l in lits]
        cl.append(sel)
        for i in range(len(sel)):
            for j in range(i + 1, len(sel)):
                cl.append([-sel[i], -sel[j]])
    # sibling leaf symmetry breaking
    if d >= 1 and not lex_sb:
        for u in range(nleaf, 2 * nleaf, 2):
            for a in lits:
                for b in lits:
                    if a > b:
                        cl.append([-L(u, a), -L(u + 1, b)])
    for t in points:
        for u in range(nleaf, 2 * nleaf):
            y = Y(u, t)
            for l in lits:
                i, neg = l // 2, l % 2
                val = ((t >> i) & 1) ^ neg
                cl.append([-L(u, l), y] if val else [-L(u, l), -y])
        for v in range(1, nint + 1):
            yv, yl, yr, a = Y(v, t), Y(2 * v, t), Y(2 * v + 1, t), A(v)
            cl += [[-a, -yv, yl], [-a, -yv, yr], [-a, yv, -yl, -yr],
                   [a, yv, -yl], [a, yv, -yr], [a, -yv, yl, yr]]
        root = Y(1, t) if d >= 1 else Y(1, t)
        cl.append([root] if (f >> t) & 1 else [-root])
    if lex_sb and d >= 1:
        P = sorted(points)
        for v in range(1, nint + 1):
            # Y(2v, .) <=lex Y(2v+1, .) over P
            prev = None  # "prefix equal" variable; None means True
            for idx, t in enumerate(P):
                a, b = Y(2 * v, t), Y(2 * v + 1, t)
                pre = [] if prev is None else [-prev]
                cl.append(pre + [-a, b])            # prefix equal -> a_t <= b_t
                if idx + 1 < len(P):
                    e = pool.id(("E", v, idx))
                    cl.append(pre + [-a, -b, e])    # prefix equal & a=b -> e
                    cl.append(pre + [a, b, e])
                    prev = e
    return cl, pool


def decode_tree(model, pool, n, d):
    m = set(x for x in model if x > 0)
    nint = (1 << d) - 1
    nleaf = 1 << d
    tree = {}
    for v in range(1, nint + 1):
        tree[v] = "AND" if pool.id(("A", v)) in m else "OR"
    for u in range(nleaf, 2 * nleaf):
        for l in range(2 * n):
            if pool.id(("L", u, l)) in m:
                tree[u] = l
    return tree


def eval_tree(tree, n, d):
    """Truth table computed by a decoded complete tree."""
    nleaf = 1 << d
    full = (1 << (1 << n)) - 1
    memo = {}

    def lit_tt(l):
        i, neg = l // 2, l % 2
        tt = 0
        for t in range(1 << n):
            if ((t >> i) & 1) ^ neg:
                tt |= 1 << t
        return tt

    def ev(v):
        if v >= nleaf:
            return lit_tt(tree[v])
        a, b = ev(2 * v), ev(2 * v + 1)
        return (a & b) if tree[v] == "AND" else (a | b)
    return ev(1) & full


def tree_str(tree, n, d, v=1):
    nleaf = 1 << d
    if v >= nleaf:
        l = tree[v]
        return ("~" if l % 2 else "") + "x%d" % (l // 2)
    a, b = tree_str(tree, n, d, 2 * v), tree_str(tree, n, d, 2 * v + 1)
    if a == b:
        return a
    op = "&" if tree[v] == "AND" else "|"
    return "(" + a + op + b + ")"


def depth_at_most(f, n, d, solver="cadical195", seed=0, init_points=24, return_cnf=False,
                  timeout=None, lex_sb=False):
    """Decide D(f) <= d by CEGAR.  Returns (result, tree_or_None, points, cnf_or_None)
    where result is True / False, or None if `timeout` seconds elapsed.

    Time limits are enforced with chunked conflict budgets (PySAT's CaDiCaL
    backend does not support interrupt(); an earlier timer-based version
    therefore only checked the limit between CEGAR iterations -- it never
    produced wrong answers, but limits were not enforced inside a solve)."""
    rng = random.Random(seed)
    allpts = list(range(1 << n))
    pts = set(rng.sample(allpts, min(init_points, len(allpts))))
    t_start = time.time()
    while True:
        cnf, pool = depth_cnf(f, n, d, sorted(pts), lex_sb=lex_sb)
        with Solver(name=solver, bootstrap_with=cnf) as sv:
            if timeout is None:
                ok = sv.solve()
            else:
                ok = None
                while ok is None:
                    if time.time() - t_start > timeout:
                        return None, None, sorted(pts), None
                    sv.conf_budget(20000)
                    ok = sv.solve_limited()
            if not ok:
                return False, None, sorted(pts), (cnf if return_cnf else None)
            tree = decode_tree(sv.get_model(), pool, n, d)
        h = eval_tree(tree, n, d)
        diff = h ^ f
        if diff == 0:
            return True, tree, sorted(pts), None
        bad = [t for t in allpts if (diff >> t) & 1]
        pts.add(rng.choice(bad))


def trivial_depth_lb(f, n):
    k = len(essential_vars(f, n))
    if k <= 1:
        return 0
    return (k - 1).bit_length()  # ceil(log2 k)


def min_depth(f, n, ub=None, solver="cadical195", verbose=False, lex_sb=False):
    """Exact D(f).  Scans d upward from the trivial lower bound.

    Returns (D, tree, log) where log = [(d, result, seconds, #points)].
    """
    k = len(essential_vars(f, n))
    if k == 0:
        return 0, None, []  # constant (not a De Morgan formula; reported as 0)
    log = []
    d = trivial_depth_lb(f, n)
    while True:
        if ub is not None and d >= ub:
            # still verify ub by finding a formula (cheap) unless provided otherwise
            pass
        st = time.time()
        ok, tree, pts, _ = depth_at_most(f, n, d, solver, lex_sb=lex_sb)
        log.append((d, ok, round(time.time() - st, 2), len(pts)))
        if verbose:
            print("   d=%d %s %.2fs |P|=%d" % (d, "SAT" if ok else "UNSAT", time.time() - st, len(pts)), flush=True)
        if ok:
            return d, tree, log
        d += 1
