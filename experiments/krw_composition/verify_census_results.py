"""
Merge and verify the shard outputs of h1_census.py for one census file.

Checks, for every class line "<tt hex> <L> <orbit>" of the census file:
  * both instances (<tt>_AND, <tt>_OR) are present exactly once;
  * the record's g_tt is the class truth table, m is correct and ell = L;
  * the verdict is "UNSAT ... (Lemma S)";
  * the survival DRUP certificate is present with verified == true and a
    checker line starting with "VERIFIED";
  * all_certificates_verified == true.
Optionally (--hyp FILE...) the hypothesis certificates of certify_census_hyp.py:
  every class has a record with ell = L and verified "D_ge_4" and "L_ge_ell"
  certificates.

Usage: python3 verify_census_results.py CENSUS_FILE M OUT_JSON SHARD_JSON... [--hyp HYP_JSON...]
Exit code 0 iff every check passes; prints a summary.
"""
import json
import sys


def load_census(path):
    out = []
    for line in open(path):
        if line.strip() and not line.startswith("#"):
            h, L, orb = line.split()[:3]
            out.append((h, int(L), int(orb)))
    return out


def main():
    args = sys.argv[1:]
    hyp_files = []
    if "--hyp" in args:
        i = args.index("--hyp")
        hyp_files = args[i + 1:]
        args = args[:i]
    census_path, m, out_path, shards = args[0], int(args[1]), args[2], args[3:]
    census = load_census(census_path)
    recs = []
    for s in shards:
        recs += json.load(open(s))
    by_key = {}
    problems = []
    for r in recs:
        k = (int(r["g_tt"], 2), r["form"])
        if k in by_key:
            problems.append("duplicate instance %s" % r["key"])
        by_key[k] = r
    for h, L, _ in census:
        g = int(h, 16)
        for form in ("AND", "OR"):
            key = "%s_%s" % (h, form)
            r = by_key.get((g, form))
            if r is None:
                problems.append("missing %s" % key)
                continue
            if int(r["g_tt"], 2) != g or r["m"] != m or r["ell"] != L or r["form"] != form or r["D"] != 4:
                problems.append("parameter mismatch %s" % key)
            if not r.get("survival", "").startswith("UNSAT"):
                problems.append("verdict %s: %s" % (key, r.get("survival")))
            c = r.get("survival_certificate", {})
            if c.get("verified") is not True or not c.get("checker", "").startswith("VERIFIED"):
                problems.append("certificate %s: %s" % (key, c))
            if r.get("all_certificates_verified") is not True:
                problems.append("all_certificates_verified %s" % key)
    extra = set(by_key) - {(int(h, 16), f) for h, _, _ in census for f in ("AND", "OR")}
    if extra:
        problems.append("%d records not in the census" % len(extra))
    hyp_ok = None
    if hyp_files:
        hyp = {}
        for f in hyp_files:
            for r in json.load(open(f)):
                hyp[int(r["g"], 16)] = r
        bad = 0
        for h, L, _ in census:
            r = hyp.get(int(h, 16))
            ok = (r is not None and r.get("ell") == L
                  and r.get("D_ge_4", {}).get("verified") is True
                  and r.get("D_ge_4", {}).get("checker", "").startswith("VERIFIED")
                  and r.get("L_ge_ell", {}).get("verified") is True
                  and r.get("L_ge_ell", {}).get("checker", "").startswith("VERIFIED"))
            if not ok:
                bad += 1
                problems.append("hypothesis certificate missing/failed for %s" % h)
        hyp_ok = bad == 0
    secs = [r.get("seconds", 0) for r in by_key.values()]
    print("census classes: %d; instances expected %d, found %d" % (len(census), 2 * len(census), len(by_key)))
    print("problems: %d" % len(problems))
    for p in problems[:20]:
        print("  " + p)
    if secs:
        print("seconds per instance: mean %.1f, max %.1f" % (sum(secs) / len(secs), max(secs)))
    if hyp_files:
        print("hypothesis certificates: %s" % ("all verified" if hyp_ok else "INCOMPLETE/FAILED"))
    if not problems:
        merged = [by_key[(int(h, 16), f)] for h, _, _ in census for f in ("AND", "OR")]
        with open(out_path, "w") as fh:
            json.dump(merged, fh, indent=1)
        print("wrote %s" % out_path)
    sys.exit(0 if not problems else 1)


if __name__ == "__main__":
    main()
