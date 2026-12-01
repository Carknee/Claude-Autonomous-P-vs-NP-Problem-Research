"""
formula_sizedepth_sat.py -- exact L_{<=d}(f): the minimum number of leaves of
a De Morgan formula of depth <= d computing f, via SAT (with CEGAR).

Model
-----
De Morgan formulas: binary AND/OR gates, leaves are literals x_i / NOT x_i
(no constant leaves; f is assumed non-constant).  Depth = longest
root-to-leaf path (a single leaf has depth 0).

Encoding of "some formula of depth <= d with <= s leaves agrees with f on P"
---------------------------------------------------------------------------
Positions are the nodes of the complete binary tree of depth d (heap
numbering 1 .. 2^(d+1)-1).  Every formula of depth <= d embeds in it: the
root sits at position 1 and the children of a gate at position v sit at 2v,
2v+1.  Variables:
  act(v)    position v is used;
  gate(v)   v is a gate (only for v < 2^d; bottom positions are never gates);
  A(v)      gate type (True = AND);
  L(v,l)    v is a leaf labelled with literal l;
  Y(v,t)    value of the sub-formula at v on input t (only meaningful if act).
Constraints: act(1); a used non-gate position is a leaf with exactly one
literal; an unused position has no literal and is not a gate; a gate's two
children are used; a used child has a used gate parent; gate/leaf semantics on
every t in P; root value = f(t).  The number of leaves (used non-gate
positions) is bounded by s with a sequential-counter cardinality encoding.

Symmetry breaking: none (kept simple and obviously sound).

Lower bounds: UNSAT on (f, d, s, P) for any subset P of inputs implies
L_{<=d}(f) > s.  SAT answers are accepted only after the decoded formula is
checked on all 2^n inputs (CEGAR adds a disagreeing input otherwise).
"""
import random
import time

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver


def sizedepth_cnf(f, n, d, s, points):
    pool = IDPool()
    cl = []
    npos = (1 << (d + 1)) - 1
    nint = (1 << d) - 1
    lits = list(range(2 * n))

    act = lambda v: pool.id(("act", v))      # noqa: E731
    gate = lambda v: pool.id(("gate", v))    # noqa: E731
    A = lambda v: pool.id(("A", v))          # noqa: E731
    L = lambda v, l: pool.id(("L", v, l))    # noqa: E731
    Y = lambda v, t: pool.id(("Y", v, t))    # noqa: E731
    leaf = lambda v: pool.id(("leaf", v))    # noqa: E731

    cl.append([act(1)])
    for v in range(1, npos + 1):
        is_int = v <= nint
        # leaf(v) <-> act(v) & ~gate(v)
        if is_int:
            cl += [[-leaf(v), act(v)], [-leaf(v), -gate(v)], [leaf(v), -act(v), gate(v)]]
            cl.append([-gate(v), act(v)])
            cl += [[-gate(v), act(2 * v)], [-gate(v), act(2 * v + 1)]]
        else:
            cl += [[-leaf(v), act(v)], [leaf(v), -act(v)]]
        if v > 1:
            cl.append([-act(v), gate(v // 2)])
        sel = [L(v, l) for l in lits]
        cl.append([-leaf(v)] + sel)
        for x in sel:
            cl.append([leaf(v), -x])
        for i in range(len(sel)):
            for j in range(i + 1, len(sel)):
                cl.append([-sel[i], -sel[j]])
    for t in points:
        for v in range(1, npos + 1):
            y = Y(v, t)
            for l in lits:
                i, neg = l // 2, l % 2
                val = ((t >> i) & 1) ^ neg
                cl.append([-L(v, l), y] if val else [-L(v, l), -y])
            if v <= nint:
                g, a, yl, yr = gate(v), A(v), Y(2 * v, t), Y(2 * v + 1, t)
                cl += [[-g, -a, -y, yl], [-g, -a, -y, yr], [-g, -a, y, -yl, -yr],
                       [-g, a, y, -yl], [-g, a, y, -yr], [-g, a, -y, yl, yr]]
        cl.append([Y(1, t)] if (f >> t) & 1 else [-Y(1, t)])
    leaves = [leaf(v) for v in range(1, npos + 1)]
    card = CardEnc.atmost(lits=leaves, bound=s, top_id=pool.top, encoding=EncType.seqcounter)
    cl += card.clauses  # (no pool.id() calls after this point)
    return cl, pool


def decode(model, pool, n, d):
    m = set(x for x in model if x > 0)
    npos = (1 << (d + 1)) - 1
    tree = {}
    for v in range(1, npos + 1):
        if pool.obj2id.get(("gate", v)) in m:
            tree[v] = "AND" if pool.obj2id.get(("A", v)) in m else "OR"
        elif pool.obj2id.get(("leaf", v)) in m:
            for l in range(2 * n):
                if pool.obj2id.get(("L", v, l)) in m:
                    tree[v] = l
    return tree


def _lit_tt(l, n):
    i, neg = l // 2, l % 2
    tt = 0
    for t in range(1 << n):
        if ((t >> i) & 1) ^ neg:
            tt |= 1 << t
    return tt


def evaluate(tree, n, v=1):
    x = tree[v]
    if isinstance(x, int):
        return _lit_tt(x, n)
    a, b = evaluate(tree, n, 2 * v), evaluate(tree, n, 2 * v + 1)
    return (a & b) if x == "AND" else (a | b)


def leaves_depth(tree, v=1):
    """(number of leaves, depth) of a decoded formula."""
    x = tree[v]
    if isinstance(x, int):
        return 1, 0
    l1, d1 = leaves_depth(tree, 2 * v)
    l2, d2 = leaves_depth(tree, 2 * v + 1)
    return l1 + l2, 1 + max(d1, d2)


def to_str(tree, v=1):
    x = tree[v]
    if isinstance(x, int):
        return ("~" if x % 2 else "") + "x%d" % (x // 2)
    op = "&" if x == "AND" else "|"
    return "(" + to_str(tree, 2 * v) + op + to_str(tree, 2 * v + 1) + ")"


def exists(f, n, d, s, solver="cadical195", seed=0, init_points=24, timeout=None):
    """Decide L_{<=d}(f) <= s.  Returns (result, tree_or_None, points); result is
    True / False, or None on timeout."""
    full = (1 << (1 << n)) - 1
    rng = random.Random(seed)
    allpts = list(range(1 << n))
    pts = set(rng.sample(allpts, min(init_points, len(allpts))))
    t0 = time.time()
    while True:
        cnf, pool = sizedepth_cnf(f, n, d, s, sorted(pts))
        with Solver(name=solver, bootstrap_with=cnf) as sv:
            ok = None
            while ok is None:
                if timeout is not None and time.time() - t0 > timeout:
                    return None, None, sorted(pts)
                sv.conf_budget(20000)
                ok = sv.solve_limited()
            if not ok:
                return False, None, sorted(pts)
            tree = decode(sv.get_model(), pool, n, d)
        h = evaluate(tree, n) & full
        diff = h ^ f
        if diff == 0:
            nl, dep = leaves_depth(tree)
            assert nl <= s and dep <= d, (nl, dep, s, d)
            return True, tree, sorted(pts)
        bad = [t for t in allpts if (diff >> t) & 1]
        pts.add(rng.choice(bad))


def min_leaves(f, n, d, s_lo=1, s_hi=None, timeout=None, verbose=False):
    """Exact L_{<=d}(f) by upward scan from s_lo.  Returns (L, tree, log) or
    (None, None, log) if a timeout occurs or s_hi is exceeded."""
    log = []
    s = s_lo
    while s_hi is None or s <= s_hi:
        t0 = time.time()
        res, tree, pts = exists(f, n, d, s, timeout=timeout)
        log.append((s, res, round(time.time() - t0, 2), len(pts)))
        if verbose:
            print("  L<=%d ? s=%d: %s (%.1fs, %d pts)" % (d, s, res, time.time() - t0, len(pts)), flush=True)
        if res is None:
            return None, None, log
        if res:
            return s, tree, log
        s += 1
    return None, None, log
