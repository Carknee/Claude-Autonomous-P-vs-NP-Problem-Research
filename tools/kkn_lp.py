"""
kkn_lp.py -- rigorous De Morgan formula-size lower bounds from the
Karchmer-Kushilevitz-Nisan fractional partition bound of the KW relation.

Setting.  A = f^{-1}(1), B = f^{-1}(0).  A *monochromatic rectangle* is
S x T with S subset A, T subset B and a coordinate i, bit b such that every
s in S has s_i = b and every t in T has t_i = 1-b.  The leaves of a KW protocol
(equivalently of a De Morgan formula, Karchmer-Wigderson) partition A x B into
monochromatic rectangles, so L(f) >= (minimum partition size).

Certificate.  For ANY real weights y on the cells A x B (signs allowed),
    L(f) >= sum_c y_c / max_R sum_{c in R} y_c        (if the max is > 0),
because for an optimal partition P:  sum_c y_c = sum_{R in P} y(R) <= |P| max_R y(R).
We find good weights y as optimal duals of the fractional partition LP
    min sum_R w_R   s.t.  sum_{R containing c} w_R = 1 for every cell c,  w >= 0
(column generation; pricing = maximum-weight monochromatic rectangle), and
then VERIFY the bound exactly: y is rounded to integers and max_R y(R) is
recomputed by exhaustive enumeration in exact integer arithmetic.  The final
number is therefore rigorous regardless of floating-point issues in the LP.

Exhaustive pricing enumerates subsets of the smaller side of each block
(i, b); this is exact but limited to blocks whose smaller side has <= MAXK
elements (default 18).  If a block exceeds the limit the tool refuses.
"""
from fractions import Fraction
import itertools

import numpy as np
from scipy.optimize import linprog

MAXK = 18


def blocks(f, n):
    A = [t for t in range(1 << n) if (f >> t) & 1]
    B = [t for t in range(1 << n) if not (f >> t) & 1]
    ai = {a: k for k, a in enumerate(A)}
    bi = {b: k for k, b in enumerate(B)}
    out = []
    for i in range(n):
        for b in (0, 1):
            S = [ai[a] for a in A if ((a >> i) & 1) == b]
            T = [bi[t] for t in B if ((t >> i) & 1) == 1 - b]
            if S and T:
                out.append((i, b, S, T))
    return A, B, out


def _subset_matrix(k):
    """All 2^k subsets of range(k) as a 0/1 matrix (2^k x k)."""
    idx = np.arange(1 << k, dtype=np.int64)
    return ((idx[:, None] >> np.arange(k)[None, :]) & 1).astype(np.int64)


def top_rects(Y, blk, k_top=10):
    """The k_top best rectangles (by y-weight) of one block, for column generation."""
    (i, b, S, T) = blk
    M = Y[np.ix_(S, T)]
    flip = len(S) > len(T)
    if flip:
        M = M.T
    k = M.shape[0]
    if k > MAXK:
        raise ValueError("block too large for exhaustive pricing (k=%d)" % k)
    sub = _subset_matrix(k)
    colsums = sub @ M
    vals = np.where(colsums > 0, colsums, 0).sum(axis=1)
    order = np.argsort(-vals)[:k_top]
    out = []
    for j in order:
        rows = [r for r in range(k) if sub[j, r]]
        cols = [c for c in range(M.shape[1]) if colsums[j, c] > 0]
        if flip:
            rows, cols = cols, rows
        out.append((float(vals[j]), [S[r] for r in rows], [T[c] for c in cols]))
    return out


def max_rect(Y, blks, exact=False):
    """Maximum of y(R) over monochromatic rectangles R and an argmax.
    Y: |A| x |B| array (float, or int64 when exact)."""
    best, arg = None, None
    for (i, b, S, T) in blks:
        M = Y[np.ix_(S, T)]
        flip = False
        if len(S) > len(T):
            M = M.T
            flip = True
        k = M.shape[0]
        if k > MAXK:
            raise ValueError("block too large for exhaustive pricing (k=%d)" % k)
        sub = _subset_matrix(k)
        colsums = sub @ M                          # (2^k) x (other side)
        pos = np.where(colsums > 0, colsums, 0)
        vals = pos.sum(axis=1)
        j = int(np.argmax(vals))
        v = vals[j]
        if best is None or v > best:
            rows = [r for r in range(k) if sub[j, r]]
            cols = [c for c in range(M.shape[1]) if colsums[j, c] > 0]
            if flip:
                rows, cols = cols, rows
            Sset = [S[r] for r in rows]
            Tset = [T[c] for c in cols]
            best, arg = v, (i, b, Sset, Tset)
    return best, arg


def verified_ratio(y, na, nb, blks, scale=10**6):
    """Exact (integer) certificate value sum(y)/max_R y(R) for given float duals y."""
    Yi = np.rint(np.asarray(y).reshape(na, nb) * scale).astype(np.int64)
    total = int(Yi.sum())
    mx, _ = max_rect(Yi, blks, exact=True)
    mx = int(mx)
    return Fraction(total, mx) if mx > 0 else Fraction(0)


def kkn_bound(f, n, max_iter=500, scale=10**6, verbose=False, time_budget=None,
              k_top=10, verify_every=10):
    """Returns (best exactly-verified lower bound on L(f), info).  Stops at LP
    convergence, max_iter, or time_budget seconds; the bound is rigorous in all
    cases (each candidate dual vector is verified exactly)."""
    import time as _time
    t_start = _time.time()
    A, B, blks = blocks(f, n)
    na, nb = len(A), len(B)
    ncell = na * nb
    cols = []  # each column: list of cell indices
    seen = set()

    def add(Sset, Tset):
        key = (tuple(sorted(Sset)), tuple(sorted(Tset)))
        if key in seen or not Sset or not Tset:
            return False
        seen.add(key)
        cols.append([s * nb + t for s in Sset for t in Tset])
        return True
    # initial columns: single cells (always monochromatic) and maximal block rectangles
    for s in range(na):
        for t in range(nb):
            add([s], [t])
    for (i, b, S, T) in blks:
        add(S, T)
    y = None
    best_bound = Fraction(0)
    for it in range(max_iter):
        m = len(cols)
        Aeq = np.zeros((ncell, m))
        for j, cl in enumerate(cols):
            Aeq[cl, j] = 1.0
        res = linprog(np.ones(m), A_eq=Aeq, b_eq=np.ones(ncell), bounds=(0, None), method="highs")
        y = res.eqlin.marginals  # duals
        Y = y.reshape(na, nb)
        v, arg = max_rect(Y, blks)
        if verbose:
            print("  iter %d: LP=%.4f  cols=%d  max y(R)=%.6f" % (it, res.fun, m, v), flush=True)
        if v <= 1 + 1e-9:
            break
        if it % verify_every == 0:
            vb_ = verified_ratio(y, na, nb, blks, scale)
            if vb_ > best_bound:
                best_bound = vb_
            if verbose:
                print("     verified bound so far: %s = %.4f" % (best_bound, float(best_bound)), flush=True)
        if time_budget is not None and _time.time() - t_start > time_budget:
            break
        added = add(arg[2], arg[3])
        # also add the k_top best rectangles of every block (faster convergence)
        for blk in blks:
            for (vb, Ss, Ts) in top_rects(Y, blk, k_top):
                if vb > 1 + 1e-9:
                    added |= add(Ss, Ts)
        if not added:
            break
    # exact verification with integer weights of the final duals
    final = verified_ratio(y, na, nb, blks, scale)
    if final > best_bound:
        best_bound = final
    return best_bound, {"lp_value_last": float(res.fun), "iterations": it + 1,
                        "columns": len(cols), "converged": bool(v <= 1 + 1e-9),
                        "seconds": round(_time.time() - t_start, 1)}
