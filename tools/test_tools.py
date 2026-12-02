"""
Self-tests for the tools.  Run:  cd tools && python3 test_tools.py

Covers:
  1. truth-table conventions and composition;
  2. circuit_sat vs the independent brute-force enumerator (all 3-input
     functions, both bases);
  3. formula_sat (depth) vs the independent closure computation (all
     3-input functions);
  4. DRUP checker: accepts a genuine certificate, rejects invalid proofs and
     malformed inputs (regressions for the session-1 adversarial review);
  5. non-monotonicity of the circuit CNF in s (regression) and the full
     lower-bound certificate C(MAJ3) >= 4;
  6. formula depth vs closure on all 221 non-constant 4-input NPN classes
     (pass --quick to skip).
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from boolfn import (compose, evaluate, mask, maj_tt, npn_classes, var_tt,  # noqa: E402
                    xor_tt)
from circuit_sat import build_cnf, min_circuit_size  # noqa: E402
from formula_sat import min_depth  # noqa: E402
from certify import _checker, certify_unsat  # noqa: E402

TMP = tempfile.mkdtemp(prefix="pvnp_test_")


def compile_tool(name):
    exe = os.path.join(TMP, name)
    subprocess.check_call(["g++", "-O2", "-o", exe, os.path.join(HERE, name + ".cpp")])
    return exe


def test_conventions():
    assert var_tt(0, 2) == 0b1010 and var_tt(1, 2) == 0b1100
    assert evaluate(xor_tt(3), (1, 1, 0)) == 0 and evaluate(xor_tt(3), (1, 1, 1)) == 1
    assert evaluate(maj_tt(3), (1, 0, 1)) == 1 and evaluate(maj_tt(3), (1, 0, 0)) == 0
    AND2 = 0b1000
    F = compose(AND2, 2, xor_tt(2), 2)  # (x0^x1) & (x2^x3)
    for t in range(16):
        b = [(t >> i) & 1 for i in range(4)]
        assert ((F >> t) & 1) == ((b[0] ^ b[1]) & (b[2] ^ b[3]))
    print("conventions OK")


def test_circuits_vs_brute():
    exe = compile_tool("brute_circuits")
    for basis in ("B2", "U2"):
        out = subprocess.run([exe, "3", "6", basis], capture_output=True, text=True).stdout
        brute = {int(h, 16): int(s) for h, s in (l.split() for l in out.splitlines())}
        reps, _ = npn_classes(3)
        for f in reps:
            g = f ^ (mask(3) if f & 1 else 0)
            s, _, _ = min_circuit_size(f, 3, basis)
            assert s == brute[g], (basis, f, s, brute[g])
    print("circuit_sat agrees with brute force on all 3-input NPN classes (B2, U2)")


def test_depth_vs_closure():
    exe = compile_tool("depth_closure")
    out = subprocess.run([exe, "3"], capture_output=True, text=True).stdout
    cl = {int(h, 16): int(d) for h, d in (l.split() for l in out.splitlines())}
    for f in range(1, 255):
        D, _, _ = min_depth(f, 3)
        assert D == cl[f], (f, D, cl[f])
    print("formula_sat depth agrees with closure on all 254 non-constant 3-input functions")


def test_drup():
    g = maj_tt(3)
    cl, _ = build_cnf(g, 3, 3, "B2")  # MAJ3 has no 3-gate circuit
    ok, msg, _ = certify_unsat(cl, "maj3", "glucose4")
    assert ok, msg
    chk = _checker()
    cnf = os.path.join(TMP, "x.cnf")
    with open(cnf, "w") as fh:
        fh.write("p cnf 2 2\n1 2 0\n-1 2 0\n")  # satisfiable
    bad = os.path.join(TMP, "x.drup")
    with open(bad, "w") as fh:
        fh.write("2 0\n0\n")
    r = subprocess.run([chk, cnf, bad], capture_output=True, text=True)
    assert r.returncode != 0 and "FAILED" in r.stdout
    with open(bad, "w") as fh:
        fh.write("-2 0\n0\n")
    r = subprocess.run([chk, cnf, bad], capture_output=True, text=True)
    assert r.returncode != 0 and "FAILED" in r.stdout
    # malformed inputs must give a PARSE ERROR, never VERIFIED
    attacks = {
        "satlib_percent": ("p cnf 1 1\n1 0\n%\n0\n", "0\n"),
        "nonint_token": ("p cnf 2 2\n1 x 0\n2 0\n", "0\n"),
        "split_clause_ok": ("p cnf 2 4\n1\n2 0\n-1 2 0\n1 -2 0\n-1 -2 0\n", "2 0\n0\n"),
        "overflow": ("p cnf 2 1\n99999999999999999999 0\n", "0\n"),
        "count_mismatch": ("p cnf 1 2\n1 0\n", "0\n"),
        "unterminated": ("p cnf 2 2\n1 2 0\n-1\n", "0\n"),
        "huge_var": ("p cnf 1073741823 1\n1073741823 0\n", "0\n"),
        "bad_p_token": ("px cnf 1 1\n1 0\n", "0\n"),
    }
    for name, (c, pr) in attacks.items():
        with open(cnf, "w") as fh:
            fh.write(c)
        with open(bad, "w") as fh:
            fh.write(pr)
        r = subprocess.run([chk, cnf, bad], capture_output=True, text=True)
        if name == "split_clause_ok":  # genuinely UNSAT, clause split over lines
            assert r.returncode == 0 and "VERIFIED" in r.stdout, (name, r.stdout)
        else:
            assert "VERIFIED" not in r.stdout and r.returncode != 0, (name, r.stdout)
    print("DRUP checker: genuine certificate accepted, invalid proofs and malformed inputs rejected")


def test_drup_deletions():
    """Deletion support (checker version 2, session 2)."""
    import random
    chk = _checker()
    cnf = os.path.join(TMP, "del.cnf")
    prf = os.path.join(TMP, "del.drup")

    def run(c, p):
        with open(cnf, "w") as fh:
            fh.write(c)
        with open(prf, "w") as fh:
            fh.write(p)
        return subprocess.run([chk, cnf, prf], capture_output=True, text=True)
    F = "p cnf 2 4\n1 2 0\n-1 2 0\n1 -2 0\n-1 -2 0\n"
    assert "VERIFIED" in run(F, "2 0\n0\n").stdout
    # after deleting (1 2), the lemma (2) is no longer RUP -> FAILED (deletion applied)
    for dl in ("d 1 2 0\n", "d 2 1 0\n", "d 2 1 1 0\n"):
        r = run(F, dl + "2 0\n0\n")
        assert r.returncode != 0 and "FAILED" in r.stdout, (dl, r.stdout)
    # deleting a clause that is not present is ignored
    r = run(F, "d 1 -1 0\nd 2 0\n2 0\n0\n")
    assert r.returncode == 0 and "VERIFIED" in r.stdout, r.stdout
    # satisfiable formula: no sequence of deletions/lemmas yields VERIFIED
    S = "p cnf 3 3\n1 2 0\n-1 3 0\n-2 -3 0\n"
    for p in ("d 1 2 0\n0\n", "d 1 2 0\nd -1 3 0\n-3 0\n0\n", "d -2 -3 0\n3 0\n-3 0\n0\n"):
        r = run(S, p)
        assert "VERIFIED" not in r.stdout and r.returncode != 0, (p, r.stdout)
    # randomized: v2 database is always a subset of v1's, so on mutated proofs
    # "v2 VERIFIED" must imply "a deletion-free proof is VERIFIED" (checked with
    # the same binary on the proof with deletions stripped)
    from pysat.solvers import Solver
    rng = random.Random(5)
    agree = 0
    for it in range(40):
        nv = 8
        clauses = [[rng.choice([1, -1]) * rng.randint(1, nv) for _ in range(3)] for _ in range(40)]
        with Solver(name="cadical195", bootstrap_with=clauses, with_proof=True) as sv:
            if sv.solve():
                continue
            proof = [l.strip() for l in sv.get_proof()]
        body = "p cnf %d %d\n" % (nv, len(clauses)) + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses)
        for k in range(3):
            pr = list(proof)
            if k:     # mutate: drop a random non-deletion lemma
                idx = [i for i, l in enumerate(pr) if not l.startswith("d")]
                if idx:
                    pr.pop(rng.choice(idx))
            r2 = run(body, "\n".join(pr) + "\n")
            r1 = run(body, "\n".join(l for l in pr if not l.startswith("d")) + "\n")
            if "VERIFIED" in r2.stdout:
                assert "VERIFIED" in r1.stdout, (it, k)
            if k == 0:
                assert "VERIFIED" in r2.stdout, (it, r2.stdout)
            agree += 1
    print("DRUP deletions: applied, order-insensitive, unmatched ignored, never VERIFIED on SAT inputs; "
          "%d randomized proof checks consistent" % agree)


def test_circuit_lower_bound_certificates():
    from certify import certify_circuit_lower_bound
    from circuit_sat import exists_circuit
    # regression: 'exactly s gates' CNF is not monotone in s
    pattern = [int(exists_circuit(xor_tt(3), 3, s, "B2")[0]) for s in range(1, 5)]
    assert pattern == [0, 1, 0, 1], pattern
    ok, msgs = certify_circuit_lower_bound(maj_tt(3), 3, 4, "B2")
    assert ok, msgs
    print("circuit CNF non-monotonicity reproduced; C_B2(MAJ3) >= 4 certified for every s < 4")


def test_depth_vs_closure_n4():
    exe = compile_tool("depth_closure")
    out = subprocess.run([exe, "4"], capture_output=True, text=True).stdout
    cl = {int(h, 16): int(d) for h, d in (l.split() for l in out.splitlines())}
    reps, _ = npn_classes(4)
    for f in reps:
        if f in (0, mask(4)):
            continue
        D, _, _ = min_depth(f, 4)
        assert D == cl[f], (f, D, cl[f])
    print("formula_sat depth agrees with closure on all 221 non-constant 4-input NPN classes")


def test_sizedepth_vs_closure():
    """formula_sizedepth_sat: exact L_{<=d} on all (f, d) with n = 3 (d <= 5),
    and boundary checks on 40 random 4-input functions, vs size_depth_closure."""
    import random
    from formula_sizedepth_sat import min_leaves
    exe = compile_tool("size_depth_closure")

    def table(n, maxd):
        out = subprocess.run([exe, str(n), str(maxd)], capture_output=True, text=True).stdout
        T = {}
        for line in out.splitlines():
            p = line.split()
            f, D = int(p[0], 16), int(p[1])
            T[f] = {D + i: int(v) for i, v in enumerate(p[2:])}
        return T
    T3 = table(3, 5)
    k = 0
    for f, row in T3.items():
        for d, Ld in row.items():
            L, _, _ = min_leaves(f, 3, d, s_lo=1)
            assert L == Ld, (f, d, L, Ld)
            k += 1
    T4 = table(4, 6)
    rng = random.Random(3)
    keys = sorted(T4)
    rng.shuffle(keys)
    for f in keys[:40]:
        d = min(T4[f])
        Ld = T4[f][d]
        L, _, log = min_leaves(f, 4, d, s_lo=max(1, Ld - 1), s_hi=Ld)
        assert L == Ld and (Ld == 1 or log[0][1] is False), (f, d, L, Ld, log)
    print("formula_sizedepth_sat agrees with size_depth_closure (%d n=3 pairs, 40 n=4 boundaries)" % k)


def test_survival_encoding():
    """h1_survival: encoded survivor counts equal a direct simulation."""
    sys.path.insert(0, os.path.join(HERE, "..", "experiments", "krw_composition"))
    import h1_survival
    assert h1_survival.selftest(trials=150, seed=11)
    print("survival encoding matches simulation (150 random trees)")


def test_survival_plus_encoding():
    """h1_survival_plus: root-refined survivor constraints match a simulation."""
    sys.path.insert(0, os.path.join(HERE, "..", "experiments", "krw_composition"))
    import h1_survival_plus
    assert h1_survival_plus.selftest(trials=200, seed=5)
    print("Lemma S+ encoding matches simulation (200 random trees)")


def test_pairs_encoding():
    """h1_pairs: identical to survival_cnf for f = g; asymmetric controls SAT."""
    sys.path.insert(0, os.path.join(HERE, "..", "experiments", "krw_composition"))
    import h1_pairs
    assert h1_pairs.selftest() >= 18
    print("H1' pairs encoding: identity with survival_cnf and asymmetric controls pass")


if __name__ == "__main__":
    test_conventions()
    test_drup()
    test_drup_deletions()
    test_depth_vs_closure()
    test_circuits_vs_brute()
    test_circuit_lower_bound_certificates()
    test_survival_encoding()
    test_survival_plus_encoding()
    if "--quick" not in sys.argv:
        test_pairs_encoding()
        test_depth_vs_closure_n4()
        test_sizedepth_vs_closure()
    print("ALL TESTS PASSED")
