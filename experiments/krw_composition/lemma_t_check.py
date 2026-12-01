"""
Apply Lemma T (approaches/A2b_H1_and_of_two_copies.md) to every slack class
with m <= 4.

For tight g (L(g) = 2^{D(g)-1}):
  * H1 AND form is PROVED if g has no decomposition g = u1 AND u2 with
    L_{<=D-1}(u1) + L_{<=D-1}(u2) <= L(g);
  * H1 OR form is PROVED if NOT g has no such AND-decomposition.
L_{<=d} values come from tools/size_depth_closure.cpp (compiled and run here;
it agrees with depth_closure and size_closure on all non-constant 4-input
functions).

Usage: python3 lemma_t_check.py
Output: results/lemma_t_check.json
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, "..", "..", "tools")
sys.path.insert(0, TOOLS)
from boolfn import mask, npn_classes, tt_str  # noqa: E402

INF = 10 ** 9


def load_ld():
    exe = os.path.join(tempfile.mkdtemp(prefix="pvnp_sdc_"), "sdc")
    subprocess.check_call(["g++", "-O3", "-o", exe, os.path.join(TOOLS, "size_depth_closure.cpp")])
    out = subprocess.run([exe, "4", "7"], capture_output=True, text=True, check=True).stdout
    LD = {}
    for line in out.splitlines():
        p = line.split()
        f, D = int(p[0], 16), int(p[1])
        LD[f] = {D + i: int(v) for i, v in enumerate(p[2:])}
    return LD


def main():
    LD = load_ld()

    def Ld(f, d):
        if f not in LD:
            return INF
        ks = [k for k in LD[f] if k <= d]
        return LD[f][max(ks)] if ks else INF

    def and_decomp(g, d, budget):
        free = [t for t in range(16) if not (g >> t) & 1]
        for sub in range(1 << len(free)):
            u1 = g
            for k, t in enumerate(free):
                if (sub >> k) & 1:
                    u1 |= 1 << t
            c1 = Ld(u1, d)
            if c1 >= budget:
                continue
            zeros = [t for t in range(16) if not (u1 >> t) & 1]
            for s2 in range(1 << len(zeros)):
                u2 = g
                for k, t in enumerate(zeros):
                    if (s2 >> k) & 1:
                        u2 |= 1 << t
                if c1 + Ld(u2, d) <= budget:
                    assert u1 & u2 == g
                    return (u1, u2)
        return None

    M = mask(4)
    reps, _ = npn_classes(4)
    out = []
    for g in reps:
        if g in (0, M):
            continue
        D = min(LD[g])
        L = LD[g][max(LD[g])]
        if D == (L - 1).bit_length():
            continue
        rec = {"g": tt_str(g, 4), "D": D, "L": L, "tight": L == 2 ** (D - 1)}
        if rec["tight"]:
            a = and_decomp(g, D - 1, L)
            o = and_decomp((~g) & M, D - 1, L)
            rec["AND_form"] = "PROVED by Lemma T" if a is None else "not decided (decomposition %s & %s)" % (tt_str(a[0], 4), tt_str(a[1], 4))
            rec["OR_form"] = "PROVED by Lemma T" if o is None else "not decided (decomposition of NOT g exists)"
        out.append(rec)
        print(rec, flush=True)
    tight = [r for r in out if r["tight"]]
    pa = sum(1 for r in tight if r["AND_form"].startswith("PROVED"))
    po = sum(1 for r in tight if r["OR_form"].startswith("PROVED"))
    print("slack classes: %d, tight: %d; Lemma T proves AND form for %d, OR form for %d (total %d instances)"
          % (len(out), len(tight), pa, po, pa + po))
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "lemma_t_check.json"), "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
