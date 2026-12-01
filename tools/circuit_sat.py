"""
circuit_sat.py -- exact Boolean circuit size via SAT.

Model
-----
A circuit over a basis B of binary gates with n inputs and s gates is a
straight-line program: node i (n <= i < n+s) is g_i(node_j, node_k) with j < k < i
and g_i in B.  Size = number of gates.  Inputs are free (cost 0).

Bases supported
  * "B2": all binary Boolean functions.
  * "U2": all binary functions except XOR / XNOR (the De Morgan basis with free
          negations; equivalently AND/OR gates with arbitrary negations on wires).

Reduction to *normal* gates (g(0,0)=0) with a free negation at the output
--------------------------------------------------------------------------
Both B2 and U2 are closed under negating a gate's output and negating either
of a gate's inputs.  Hence every circuit can be rewritten, gate by gate in
topological order, so that every gate is normal, at the price of possibly
negating the final output -- without changing the number of gates.  At the
all-zero input every normal gate outputs 0, so the circuit computes
f XOR f(0...0).  We therefore search for a normal circuit computing
g = f XOR f(0) (which satisfies g(0)=0).  Degenerate gates (constant or
projection) never occur in a minimum circuit (they can be bypassed), so we
forbid them.  Normal non-degenerate gates:
    B2: AND(p,q), p AND NOT q, NOT p AND q, OR(p,q), XOR(p,q)
    U2: the same without XOR.

Symmetry restriction used (sound for the *minimum* size):
  every gate other than the last one has fan-out >= 1.  A minimum circuit has
  no dead gates, and the last gate is then necessarily the output.

The search returns the least s for which the encoding is satisfiable,
scanning s = 1, 2, ... .  UNSAT answers can be certified by DRUP proofs
(see tools/drup_check) -- see `certify_unsat`.
"""
import itertools
import time

from pysat.formula import IDPool
from pysat.solvers import Solver

from boolfn import var_tt, mask

# forbidden (f01, f10, f11) patterns for normal gates
_FORBID = {
    "B2": [(0, 0, 0), (0, 1, 1), (1, 0, 1)],
    "U2": [(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)],
}


def build_cnf(g, n, s, basis="B2"):
    """CNF (list of clauses, IDPool) asserting a normal circuit of exactly s gates computes g.

    g must satisfy g(0) = 0.
    """
    assert (g & 1) == 0
    pool = IDPool()
    clauses = []
    N = n + s
    T = list(range(1, 1 << n))  # t = 0 is automatic for normal circuits

    def S(i, j, k):
        return pool.id(("S", i, j, k))

    def F(i, p, q):
        return pool.id(("F", i, p, q))

    def X(i, t):
        return pool.id(("X", i, t))

    for i in range(n, N):
        pairs = list(itertools.combinations(range(i), 2))
        sel = [S(i, j, k) for (j, k) in pairs]
        clauses.append(sel)  # at least one
        for a, b in itertools.combinations(sel, 2):  # at most one
            clauses.append([-a, -b])
        for pat in _FORBID[basis]:
            cl = []
            for (pq, bit) in zip([(0, 1), (1, 0), (1, 1)], pat):
                v = F(i, *pq)
                cl.append(-v if bit else v)
            clauses.append(cl)
        for (j, k) in pairs:
            sv = S(i, j, k)
            for t in T:
                for p in (0, 1):
                    for q in (0, 1):
                        base = [-sv]
                        sat = False
                        # literal "node j != p at t"
                        for (node, val) in ((j, p), (k, q)):
                            if node < n:
                                if ((t >> node) & 1) != val:
                                    sat = True
                            else:
                                x = X(node, t)
                                base.append(-x if val else x)
                        if sat:
                            continue
                        xi = X(i, t)
                        if p == 0 and q == 0:
                            clauses.append(base + [-xi])
                        else:
                            fv = F(i, p, q)
                            clauses.append(base + [-xi, fv])
                            clauses.append(base + [xi, -fv])
    # output
    out = N - 1
    for t in T:
        x = X(out, t)
        clauses.append([x] if (g >> t) & 1 else [-x])
    # no dead gates (except the output)
    for i in range(n, N - 1):
        users = []
        for i2 in range(i + 1, N):
            for j in range(i2):
                if j == i:
                    continue
                a, b = min(i, j), max(i, j)
                users.append(S(i2, a, b))
        clauses.append(users)
    return clauses, pool


def decode(model, pool, n, s):
    mset = set(l for l in model if l > 0)
    gates = []
    for i in range(n, n + s):
        jk = None
        for j in range(i):
            for k in range(j + 1, i):
                if pool.id(("S", i, j, k)) in mset:
                    jk = (j, k)
        f = {(0, 0): 0}
        for pq in [(0, 1), (1, 0), (1, 1)]:
            f[pq] = 1 if pool.id(("F", i, pq[0], pq[1])) in mset else 0
        gates.append((jk[0], jk[1], f))
    return gates


def simulate(gates, n):
    vals = [var_tt(i, n) for i in range(n)]
    M = mask(n)
    for (j, k, f) in gates:
        a, b = vals[j], vals[k]
        v = 0
        if f[(0, 1)]:
            v |= (~a) & b
        if f[(1, 0)]:
            v |= a & (~b)
        if f[(1, 1)]:
            v |= a & b
        vals.append(v & M)
    return vals[-1]


def trivial_size(f, n):
    """0 if f is constant or a literal, else None."""
    g = f ^ (mask(n) if f & 1 else 0)
    if g == 0:
        return 0
    for i in range(n):
        if g == var_tt(i, n):
            return 0
    return None


def exists_circuit(f, n, s, basis="B2", solver="cadical195", proof=False):
    g = f ^ (mask(n) if f & 1 else 0)
    clauses, pool = build_cnf(g, n, s, basis)
    with Solver(name=solver, bootstrap_with=clauses, with_proof=proof) as sv:
        res = sv.solve()
        if res:
            gates = decode(sv.get_model(), pool, n, s)
            assert simulate(gates, n) == g, "decoded circuit does not compute g"
            return True, gates, None, clauses
        prf = sv.get_proof() if proof else None
        return False, None, prf, clauses


def min_circuit_size(f, n, basis="B2", smax=20, solver="cadical195", verbose=False):
    """Exact minimum circuit size of f over `basis`.

    Returns (size, gates, log) where log records time per s.
    """
    t0 = trivial_size(f, n)
    if t0 is not None:
        return 0, [], []
    log = []
    for s in range(1, smax + 1):
        st = time.time()
        ok, gates, _, cl = exists_circuit(f, n, s, basis, solver)
        log.append((s, ok, round(time.time() - st, 3), len(cl)))
        if verbose:
            print("  s=%d %s %.2fs (%d clauses)" % (s, "SAT" if ok else "UNSAT", time.time() - st, len(cl)), flush=True)
        if ok:
            return s, gates, log
    return None, None, log


def gates_str(gates, n):
    names = {(0, 1, 1, 0): "XOR", (0, 0, 0, 1): "AND", (0, 1, 1, 1): "OR",
             (0, 0, 1, 0): "ANDN", (0, 1, 0, 0): "NANDR"}
    out = []
    for idx, (j, k, f) in enumerate(gates):
        key = (f[(0, 0)], f[(0, 1)], f[(1, 0)], f[(1, 1)])
        nm = {"XOR": "XOR", "AND": "AND", "OR": "OR", "ANDN": "a&~b", "NANDR": "~a&b"}[names[key]]
        def nd(x):
            return "x%d" % x if x < n else "g%d" % (x - n)
        out.append("g%d = %s(%s, %s)" % (idx, nm, nd(j), nd(k)))
    return "; ".join(out)
