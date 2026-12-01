"""
certify.py -- produce and independently check UNSAT certificates.

certify_unsat(clauses, tag, solver) writes the CNF and the solver's DRUP proof
to a work directory and runs tools/drup_check/drup_check on them.  Returns
(verified: bool, message: str, n_proof_lines: int).

The checker binary is compiled from drup_check.cpp on first use in each
process, into a private temporary directory (never reusing a binary found on
disk, so a stale or planted binary cannot be picked up).

IMPORTANT (adversarial review, session 1): the circuit-size CNF of
circuit_sat.build_cnf encodes "exactly s gates, no dead gates" and is NOT
monotone in s (e.g. XOR_3 over B2: SAT at s=2, UNSAT at s=3).  A single UNSAT
certificate at s therefore does NOT show C(f) > s.  Use
certify_circuit_lower_bound, which certifies every s' < s0.  The formula-depth
CNF is monotone in d (padding argument), so one certificate suffices there.
"""
import os
import subprocess
import tempfile

from pysat.solvers import Solver

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "drup_check", "drup_check.cpp")
_BIN = None


def _checker():
    global _BIN
    if _BIN is None:
        d = tempfile.mkdtemp(prefix="pvnp_drupchk_")
        exe = os.path.join(d, "drup_check")
        subprocess.check_call(["g++", "-O2", "-o", exe, SRC])
        _BIN = exe
    return _BIN


def write_dimacs(clauses, path):
    nv = 0
    for c in clauses:
        for l in c:
            nv = max(nv, abs(l))
    with open(path, "w") as fh:
        fh.write("p cnf %d %d\n" % (nv, len(clauses)))
        for c in clauses:
            fh.write(" ".join(map(str, c)) + " 0\n")


def certify_unsat(clauses, tag="inst", solver="glucose4", workdir=None, keep=False):
    workdir = workdir or tempfile.mkdtemp(prefix="pvnp_cert_")
    cnf = os.path.join(workdir, tag + ".cnf")
    prf = os.path.join(workdir, tag + ".drup")
    write_dimacs(clauses, cnf)
    with Solver(name=solver, bootstrap_with=clauses, with_proof=True) as sv:
        if sv.solve():
            return False, "formula is SATISFIABLE", 0
        proof = sv.get_proof()
    with open(prf, "w") as fh:
        for line in proof:
            fh.write(line + ("\n" if not line.endswith("\n") else ""))
    r = subprocess.run([_checker(), cnf, prf], capture_output=True, text=True)
    msg = (r.stdout + r.stderr).strip()
    ok = r.returncode == 0 and "VERIFIED" in r.stdout
    if not keep:
        for p in (cnf, prf):
            try:
                os.remove(p)
            except OSError:
                pass
    return ok, msg, len(proof)


def certify_circuit_lower_bound(f, n, s0, basis="B2", solver="cadical195"):
    """Machine-checked proof that C_basis(f) >= s0: certify UNSAT of the
    'exactly s gates' CNF for EVERY s = 1 .. s0-1 (needed because that CNF is
    not monotone in s; see module docstring).  Also checks that f is not
    trivial (size 0).  Returns (ok, list of per-s messages)."""
    from circuit_sat import build_cnf, trivial_size
    from boolfn import mask
    if s0 <= 0:
        return True, []
    if trivial_size(f, n) is not None:
        return False, ["f is trivial (size 0)"]
    g = f ^ (mask(n) if f & 1 else 0)
    msgs = []
    for s in range(1, s0):
        cl, _ = build_cnf(g, n, s, basis)
        ok, msg, _ = certify_unsat(cl, "circ_s%d" % s, solver)
        msgs.append("s=%d: %s" % (s, msg.splitlines()[0] if msg else ""))
        if not ok:
            return False, msgs
    return True, msgs
