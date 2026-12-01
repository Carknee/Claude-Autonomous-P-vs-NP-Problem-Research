"""
khrapchenko.py -- rigorous formula-size lower bounds via Khrapchenko's theorem.

Theorem (Khrapchenko 1971).  For any A subset f^{-1}(1), B subset f^{-1}(0),
    L(f) >= |E(A,B)|^2 / (|A| |B|),
where E(A,B) is the set of hypercube edges (pairs differing in exactly one
coordinate) between A and B.  Hence D(f) >= ceil(log2 L(f)).

Any choice of (A, B) gives a valid bound; we try A = f^{-1}(1), B = f^{-1}(0),
and then a greedy local search that removes single points while the ratio
increases.  The returned bound is always a valid lower bound (the search only
affects how strong it is).
"""
from fractions import Fraction


def edges_count(A, B, n):
    Bs = set(B)
    return sum(1 for a in A for i in range(n) if (a ^ (1 << i)) in Bs)


def khrapchenko_bound(f, n, search=True, max_rounds=200):
    A = [t for t in range(1 << n) if (f >> t) & 1]
    B = [t for t in range(1 << n) if not (f >> t) & 1]
    if not A or not B:
        return Fraction(0), (A, B)

    def ratio(A, B):
        e = edges_count(A, B, n)
        return Fraction(e * e, len(A) * len(B))
    best = ratio(A, B)
    if search:
        A, B = set(A), set(B)
        improved = True
        rounds = 0
        while improved and rounds < max_rounds:
            improved = False
            rounds += 1
            for S in (A, B):
                for p in list(S):
                    if len(S) == 1:
                        break
                    S.remove(p)
                    r = ratio(A, B)
                    if r > best:
                        best = r
                        improved = True
                    else:
                        S.add(p)
        A, B = sorted(A), sorted(B)
    return best, (A, B)


def depth_lb_from_size(Lbound):
    """ceil(log2(ceil(L)))  for a Fraction lower bound on L."""
    import math
    L = math.ceil(Lbound)
    return (L - 1).bit_length() if L >= 1 else 0
