"""
Validation of formula_sizedepth_sat.py against the exhaustive closure
size_depth_closure.cpp (the run reported in approaches/A2b, session 2):
  * n = 3: every (f, d) pair in the closure table (d <= 5): exact L_{<=d} by
    upward scan from s = 1;
  * n = 4: 300 random functions (seed 1) x their 3 smallest depths: boundary
    check (L-1 UNSAT, L SAT).
Usage: python3 validation/validate_sizedepth.py   (compiles the closure itself; ~25 min)
Recorded output: validation/validate_sizedepth.log
"""
import os
import random
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, "..")
sys.path.insert(0, TOOLS)
from formula_sizedepth_sat import min_leaves  # noqa: E402


def table(exe, n, maxd):
    out = subprocess.run([exe, str(n), str(maxd)], capture_output=True, text=True, check=True).stdout
    T = {}
    for line in out.splitlines():
        p = line.split()
        f, D = int(p[0], 16), int(p[1])
        T[f] = {D + i: int(v) for i, v in enumerate(p[2:])}
    return T


def main():
    exe = os.path.join(tempfile.mkdtemp(prefix="pvnp_sdc_"), "sdc")
    subprocess.check_call(["g++", "-O3", "-o", exe, os.path.join(TOOLS, "size_depth_closure.cpp")])
    T3, T4 = table(exe, 3, 5), table(exe, 4, 7)
    mism = cnt = 0
    t0 = time.time()
    for f, row in T3.items():
        for d, Ld in row.items():
            L, _, _ = min_leaves(f, 3, d, s_lo=1)
            cnt += 1
            if L != Ld:
                mism += 1
                print("MISMATCH n=3", hex(f), d, L, Ld)
    print("n=3: %d (f,d) pairs checked, %d mismatches, %.1fs" % (cnt, mism, time.time() - t0), flush=True)
    rng = random.Random(1)
    keys = list(T4)
    rng.shuffle(keys)
    cnt = 0
    t0 = time.time()
    for f in keys[:300]:
        row = T4[f]
        for d in sorted(row)[:3]:
            Ld = row[d]
            L, _, log = min_leaves(f, 4, d, s_lo=max(1, Ld - 1), s_hi=Ld)
            cnt += 1
            if L != Ld or (Ld > 1 and log[0][1] is not False):
                mism += 1
                print("MISMATCH n=4", hex(f), d, L, Ld, log)
    print("n=4: %d (f,d) pairs boundary-checked, total mismatches %d, %.1fs" % (cnt, mism, time.time() - t0))


if __name__ == "__main__":
    main()
