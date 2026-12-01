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


if __name__ == "__main__":
    test_conventions()
    test_drup()
    test_depth_vs_closure()
    test_circuits_vs_brute()
    test_circuit_lower_bound_certificates()
    if "--quick" not in sys.argv:
        test_depth_vs_closure_n4()
    print("ALL TESTS PASSED")
