"""
Exact circuit size (B2 and U2) of every NPN class of n-input Boolean functions.

Usage:  python3 npn_table.py N BASIS [WORKERS]
Writes: results/npn_n{N}_{BASIS}.json  (list of {tt, size, circuit, log})

Circuit size over B2 and over U2 is invariant under permuting inputs,
negating inputs and negating the output (both bases are closed under
negating gate inputs/outputs), so one representative per NPN class suffices.
"""
import json
import os
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))

from boolfn import npn_classes, tt_str  # noqa: E402
from circuit_sat import min_circuit_size, gates_str  # noqa: E402


def work(args):
    tt, n, basis = args
    t0 = time.time()
    s, gates, log = min_circuit_size(tt, n, basis)
    return {"tt": tt, "tt_bits": tt_str(tt, n), "size": s,
            "circuit": gates_str(gates, n) if gates else "",
            "log": log, "seconds": round(time.time() - t0, 3)}


def main():
    n = int(sys.argv[1])
    basis = sys.argv[2]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    reps, _ = npn_classes(n)
    print("n=%d basis=%s: %d NPN classes" % (n, basis, len(reps)), flush=True)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    out = []
    with Pool(workers) as p:
        for r in p.imap_unordered(work, [(tt, n, basis) for tt in reps]):
            out.append(r)
            if len(out) % 20 == 0:
                print("  done %d/%d" % (len(out), len(reps)), flush=True)
    out.sort(key=lambda r: r["tt"])
    fn = os.path.join(HERE, "results", "npn_n%d_%s.json" % (n, basis))
    with open(fn, "w") as fh:
        json.dump(out, fh, indent=1)
    hist = {}
    for r in out:
        hist[r["size"]] = hist.get(r["size"], 0) + 1
    print("distribution of sizes over NPN classes:", dict(sorted(hist.items())))


if __name__ == "__main__":
    main()
