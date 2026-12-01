"""
certify.py -- produce and independently check UNSAT certificates.

certify_unsat(clauses, tag, solver) writes the CNF and the solver's DRUP proof
to a work directory and runs tools/drup_check/drup_check on them.  Returns
(verified: bool, message: str, n_proof_lines: int).

The checker binary is compiled on first use from drup_check.cpp.
"""
import os
import subprocess
import tempfile

from pysat.solvers import Solver

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "drup_check", "drup_check.cpp")
BIN = os.path.join(tempfile.gettempdir(), "pvnp_drup_check")


def _checker():
    if not os.path.exists(BIN) or os.path.getmtime(BIN) < os.path.getmtime(SRC):
        subprocess.check_call(["g++", "-O2", "-o", BIN, SRC])
    return BIN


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
