"""
boolfn.py -- Boolean function utilities used across the experiments.

Conventions (used consistently by every tool in this repository):

* A Boolean function f : {0,1}^n -> {0,1} is stored as an integer truth table
  `tt` with 2^n bits.  Bit number t (0 <= t < 2^n) of `tt` is f(x) where the
  input x is the binary expansion of t:  x_i = (t >> i) & 1  (variable x_0 is
  the least significant bit of t).
* `var_tt(i, n)` is the truth table of the projection x_i.

These conventions are tested in tools/test_tools.py.
"""
from itertools import permutations, product


def mask(n):
    return (1 << (1 << n)) - 1


def var_tt(i, n):
    tt = 0
    for t in range(1 << n):
        if (t >> i) & 1:
            tt |= 1 << t
    return tt


def from_func(fn, n):
    """Truth table of a Python predicate fn(bits) where bits is a tuple x_0..x_{n-1}."""
    tt = 0
    for t in range(1 << n):
        bits = tuple((t >> i) & 1 for i in range(n))
        if fn(bits):
            tt |= 1 << t
    return tt


def evaluate(tt, bits):
    t = 0
    for i, b in enumerate(bits):
        t |= (b & 1) << i
    return (tt >> t) & 1


def depends_on(tt, i, n):
    for t in range(1 << n):
        if not (t >> i) & 1:
            if ((tt >> t) & 1) != ((tt >> (t | (1 << i))) & 1):
                return True
    return False


def essential_vars(tt, n):
    return [i for i in range(n) if depends_on(tt, i, n)]


def symmetric_tt(n, values):
    """Symmetric function: values[k] = f(x) for |x| = k (k = 0..n)."""
    return from_func(lambda b: values[sum(b)], n)


def xor_tt(n):
    return symmetric_tt(n, [k % 2 for k in range(n + 1)])


def maj_tt(n):
    return symmetric_tt(n, [1 if 2 * k > n else 0 for k in range(n + 1)])


def threshold_tt(n, k):
    return symmetric_tt(n, [1 if w >= k else 0 for w in range(n + 1)])


def mod_tt(n, m, r=0):
    return symmetric_tt(n, [1 if w % m == r else 0 for w in range(n + 1)])


def compose(f_tt, k, g_tt, m):
    """Block composition (f o g)(x^1,...,x^k) = f(g(x^1),...,g(x^k)), each x^j in {0,1}^m.

    Variables of block j are x_{j*m}, ..., x_{j*m+m-1} of the composed function,
    which has k*m variables.
    """
    N = k * m
    tt = 0
    for t in range(1 << N):
        y = 0
        for j in range(k):
            sub = (t >> (j * m)) & ((1 << m) - 1)
            if (g_tt >> sub) & 1:
                y |= 1 << j
        if (f_tt >> y) & 1:
            tt |= 1 << t
    return tt


def compose_general(f_tt, gs):
    """(f o (g_1,...,g_k)) where gs = [(g_tt, m_j), ...] act on disjoint variable blocks."""
    k = len(gs)
    N = sum(m for _, m in gs)
    offs = []
    o = 0
    for _, m in gs:
        offs.append(o)
        o += m
    tt = 0
    for t in range(1 << N):
        y = 0
        for j, (g, m) in enumerate(gs):
            sub = (t >> offs[j]) & ((1 << m) - 1)
            if (g >> sub) & 1:
                y |= 1 << j
        if (f_tt >> y) & 1:
            tt |= 1 << t
    return tt


def transform(tt, n, perm, negmask, negout):
    """Apply an NPN transform: g(x) = negout XOR f(y) where y_{perm[i]} = x_i XOR neg_i."""
    out = 0
    for t in range(1 << n):
        s = 0
        for i in range(n):
            b = ((t >> i) & 1) ^ ((negmask >> i) & 1)
            if b:
                s |= 1 << perm[i]
        v = ((tt >> s) & 1) ^ negout
        if v:
            out |= 1 << t
    return out


def npn_canonical(tt, n):
    """Smallest truth table in the NPN orbit (brute force; fine for n <= 4)."""
    best = None
    for perm in permutations(range(n)):
        for negmask in range(1 << n):
            for negout in (0, 1):
                v = transform(tt, n, perm, negmask, negout)
                if best is None or v < best:
                    best = v
    return best


def npn_classes(n):
    """All NPN class representatives (canonical = minimal truth table) for n <= 4.

    Uses a vectorised orbit sweep for speed.
    """
    import numpy as np
    N = 1 << n
    M = 1 << N
    # position maps: for each transform, new_t -> old_s
    maps = []
    for perm in permutations(range(n)):
        for negmask in range(1 << n):
            pm = []
            for t in range(N):
                s = 0
                for i in range(n):
                    b = ((t >> i) & 1) ^ ((negmask >> i) & 1)
                    if b:
                        s |= 1 << perm[i]
                pm.append(s)
            maps.append(pm)
    allf = np.arange(M, dtype=np.int64)
    bits = ((allf[:, None] >> np.arange(N)[None, :]) & 1).astype(np.int64)
    weights = (1 << np.arange(N)).astype(np.int64)
    canon = np.full(M, M, dtype=np.int64)
    full = M - 1
    for pm in maps:
        v = bits[:, pm] @ weights
        canon = np.minimum(canon, v)
        canon = np.minimum(canon, full - v)
    reps = sorted(set(int(c) for c in canon))
    return reps, canon


def tt_str(tt, n):
    """Truth table as a bit string, f(2^n - 1) ... f(0) (most significant first)."""
    return format(tt, "0{}b".format(1 << n))
