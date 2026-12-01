"""
Explicit shallow formulas for caterpillars (AND-OR paths) via the split identity

    cat_r(x_0..x_{r-1}) = cat_{2k-1}(x_0..x_{2k-2})  OR  ( x_1 x_3 ... x_{2k-1}  AND  cat_{r-2k}(x_{2k}..) )

(distributivity: x0 | x1(x2 | x3 Z) = x0 | x1 x2 | x1 x3 Z), applied recursively
with the best k; base case the read-once formula (depth r-1).  Each formula is
checked on ALL 2^r inputs.  These are UPPER bounds on D(cat_r) only.

Combined with Lemma R (approaches/A2b): for r = 2^k, D(cat_r) >= k+1 (a depth-k
formula has <= 2^k leaves, and an r-leaf formula has depth r-1), and
L_{<=D}(cat_r) >= r+1 whenever D < r-1.  So if the construction reaches depth
k+1 for r = 2^k, then L_{<=k+1}(cat_r) >= 2^k + 1 > 2^k and Lemma 1' gives H1
for cat_r in both forms -- with no SAT solver involved.

Usage: python3 caterpillar_split.py [RMAX]     (default 18)
Output: results/caterpillar_split.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def cat_value(r, x):
    v = x[r - 1]
    for i in range(r - 2, -1, -1):
        v = (x[i] | v) if i % 2 == 0 else (x[i] & v)
    return v


def depth(F):
    return 0 if F[0] == "v" else 1 + max(depth(F[1]), depth(F[2]))


def leaves(F):
    return 1 if F[0] == "v" else leaves(F[1]) + leaves(F[2])


def ev(F, x):
    if F[0] == "v":
        return x[F[1]]
    a, b = ev(F[1], x), ev(F[2], x)
    return (a & b) if F[0] == "&" else (a | b)


def to_str(F):
    if F[0] == "v":
        return "x%d" % F[1]
    return "(" + to_str(F[1]) + F[0] + to_str(F[2]) + ")"


def balanced(op, items):
    if len(items) == 1:
        return items[0]
    h = len(items) // 2
    return (op, balanced(op, items[:h]), balanced(op, items[h:]))


def read_once(r, off, first_or=True):
    if r == 1:
        return ("v", off)
    return ("|" if first_or else "&", ("v", off), read_once(r - 1, off + 1, not first_or))


_memo = {}


def build(r, off=0):
    """Shallow formula for the OR-first caterpillar on variables off..off+r-1."""
    if (r, off) in _memo:
        return _memo[(r, off)]
    cands = [read_once(r, off)]
    for k in range(1, r):
        if 2 * k >= r:
            break
        P = build(2 * k - 1, off)
        B = balanced("&", [("v", off + 2 * j + 1) for j in range(k)])
        R = build(r - 2 * k, off + 2 * k)
        cands.append(("|", P, ("&", B, R)))
    best = min(cands, key=lambda F: (depth(F), leaves(F)))
    _memo[(r, off)] = best
    return best


def main():
    rmax = int(sys.argv[1]) if len(sys.argv) > 1 else 18
    out = []
    for r in range(1, rmax + 1):
        F = build(r)
        ok = all(ev(F, [(t >> i) & 1 for i in range(r)]) == cat_value(r, [(t >> i) & 1 for i in range(r)])
                 for t in range(1 << r))
        rec = {"r": r, "depth_upper_bound": depth(F), "leaves": leaves(F), "verified_all_inputs": ok,
               "formula": to_str(F)}
        print({k: rec[k] for k in ("r", "depth_upper_bound", "leaves", "verified_all_inputs")}, flush=True)
        out.append(rec)
    with open(os.path.join(HERE, "results", "caterpillar_split.json"), "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
