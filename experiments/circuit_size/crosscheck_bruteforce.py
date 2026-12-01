"""
Cross-check SAT-computed circuit sizes against the independent brute-force
enumerator tools/brute_circuits.cpp.

Usage: python3 crosscheck_bruteforce.py N BASIS BRUTE_OUTPUT S_MAX
  BRUTE_OUTPUT is the text output of `brute_circuits N S_MAX BASIS`.

For every NPN representative f in results/npn_n{N}_{BASIS}.json:
  g = f XOR f(0)  (normalised)
  brute size b(g) is known exactly if b(g) <= S_MAX, otherwise b(g) > S_MAX.
  Check: SAT size == b(g) when b(g) <= S_MAX, and SAT size > S_MAX otherwise.
Additionally the brute output must be NPN-invariant (checked on all functions
of every class by comparing the min over the class orbit).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from boolfn import mask, npn_classes  # noqa: E402


def main():
    n = int(sys.argv[1]); basis = sys.argv[2]; bf = sys.argv[3]; smax = int(sys.argv[4])
    brute = {}
    with open(bf) as fh:
        for line in fh:
            h, s = line.split()
            brute[int(h, 16)] = int(s)
    res = json.load(open(os.path.join(HERE, "results", "npn_n%d_%s.json" % (n, basis))))
    M = mask(n)
    ok = bad = 0
    for r in res:
        f = r["tt"]
        g = f ^ (M if f & 1 else 0)
        b = brute.get(g)
        sat = r["size"]
        if b is not None:
            good = (sat == b)
        else:
            good = (sat is not None and sat > smax)
        if good:
            ok += 1
        else:
            bad += 1
            print("MISMATCH f=%x g=%x sat=%s brute=%s" % (f, g, sat, b))
    # NPN invariance of brute force values over all normalised functions
    _, canon = npn_classes(n)
    cls_vals = {}
    inv_bad = 0
    for g in range(0, M + 1, 2):  # normalised: g(0)=0  <=> even
        c = int(canon[g])
        v = brute.get(g, -1)
        if c in cls_vals and cls_vals[c] != v:
            inv_bad += 1
        cls_vals.setdefault(c, v)
    print("n=%d %s: %d classes agree, %d mismatches; brute-force NPN-invariance violations: %d"
          % (n, basis, ok, bad, inv_bad))


if __name__ == "__main__":
    main()
