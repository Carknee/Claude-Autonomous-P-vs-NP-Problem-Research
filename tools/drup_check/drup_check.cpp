// drup_check.cpp -- small, self-contained forward RUP proof checker.
//
// Verifies that a CNF formula is unsatisfiable given a DRUP/DRAT-format proof
// in which every added clause is a RUP (reverse unit propagation) lemma.
// RAT-only lemmas are reported as failures (this checker is deliberately
// minimal so that it can be audited by reading it).
//
// Soundness argument (why "VERIFIED" implies UNSAT):
//   * Every clause in the database D is either an original clause or a lemma
//     that passed the RUP test against the then-current D.  If unit
//     propagation on D + {~l : l in C} reaches a conflict, then D |= C.
//     By induction every clause in D is implied by the original formula F.
//   * Deletion lines (session 2) remove one stored copy of the clause with
//     exactly that literal set.  Clauses that were never stored (unit,
//     tautological and empty clauses) and deletions that match nothing have
//     no effect.  Deleting only shrinks D, so D always remains a subset of
//     {original clauses} U {verified lemmas}: every clause in D is still
//     implied by F.  Top-level literals are never unassigned, even if the
//     clause that implied them (a "reason") is deleted later; each such
//     literal was derived by unit propagation from implied clauses, so it is
//     itself implied by F.  Let T be the set of top-level literals: every
//     literal in T is implied by F.  (Version 1 ignored all deletions; that
//     is also sound, only slower.)
//   * VERIFIED is printed only if unit propagation on D together with the
//     top-level literals T (no decisions) reaches a conflict.  Since D and T
//     are implied by F, F is unsatisfiable.
//   * Inputs are bounded: variable indices above MAXVAR are a PARSE ERROR
//     (prevents huge allocations / int overflow on hostile files).
//
// Usage: drup_check formula.cnf proof.drat
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <string>
#include <fstream>
#include <sstream>
#include <iostream>
#include <algorithm>
#include <unordered_map>
#include <cstdint>

using namespace std;

static int nvars = 0;
static vector<vector<int>> clauses;          // literals as signed ints
static vector<vector<int>> watches;          // indexed by lit index; clause ids watching that literal
static vector<signed char> val;              // val[var]: 0 unassigned, 1 true, -1 false
static vector<int> trail;
static size_t qhead = 0;
static bool top_conflict = false;
static vector<char> deleted;                 // deleted[cid]
static unordered_map<uint64_t, vector<int>> by_key;   // hash of sorted literal set -> clause ids

static vector<int> sorted_set(const vector<int>& c) {
    vector<int> s(c);
    sort(s.begin(), s.end());
    s.erase(unique(s.begin(), s.end()), s.end());
    return s;
}
static uint64_t key_of(const vector<int>& s) {   // s sorted, duplicate-free
    uint64_t h = 1469598103934665603ULL;
    for (int l : s) { h ^= (uint64_t)(uint32_t)l; h *= 1099511628211ULL; }
    return h;
}
static void store(int cid) {
    deleted.push_back(0);
    by_key[key_of(sorted_set(clauses[cid]))].push_back(cid);
}
// remove one stored clause with exactly this literal set (if any)
static bool delete_clause(const vector<int>& c) {
    vector<int> s = sorted_set(c);
    auto it = by_key.find(key_of(s));
    if (it == by_key.end()) return false;
    vector<int>& ids = it->second;
    for (size_t k = 0; k < ids.size(); k++) {
        int cid = ids[k];
        if (!deleted[cid] && sorted_set(clauses[cid]) == s) {
            deleted[cid] = 1;
            ids.erase(ids.begin() + k);
            return true;
        }
    }
    return false;
}

static inline int li(int lit) { return 2 * abs(lit) + (lit < 0); }
static inline int value(int lit) { int v = val[abs(lit)]; return lit > 0 ? v : -v; }
static inline void assign(int lit) { val[abs(lit)] = lit > 0 ? 1 : -1; trail.push_back(lit); }

static const int MAXVAR = 1 << 24;
static void parse_error(const char* what, const std::string& tok);
static void ensure_var(int v) {
    if (v > MAXVAR) parse_error("variable index exceeds MAXVAR", std::to_string(v));
    if (v > nvars) {
        nvars = v;
        val.resize(nvars + 1, 0);
        watches.resize(2 * nvars + 2);
    }
}

// returns true on conflict
static bool propagate() {
    while (qhead < trail.size()) {
        int p = trail[qhead++];
        int falselit = -p;
        vector<int>& ws = watches[li(falselit)];
        size_t i = 0, j = 0;
        bool conflict = false;
        for (; i < ws.size(); i++) {
            int cid = ws[i];
            if (deleted[cid]) continue;          // drop deleted clauses from the watch list
            vector<int>& c = clauses[cid];
            if (conflict) { ws[j++] = cid; continue; }
            if (c[0] == falselit) swap(c[0], c[1]);
            // now c[1] == falselit
            if (value(c[0]) == 1) { ws[j++] = cid; continue; }
            bool moved = false;
            for (size_t k = 2; k < c.size(); k++) {
                if (value(c[k]) != -1) {
                    swap(c[1], c[k]);
                    watches[li(c[1])].push_back(cid);
                    moved = true;
                    break;
                }
            }
            if (moved) continue;
            ws[j++] = cid;
            if (value(c[0]) == -1) { conflict = true; continue; }
            assign(c[0]);
        }
        ws.resize(j);
        if (conflict) return true;
    }
    return false;
}

static void backtrack(size_t sz) {
    while (trail.size() > sz) { val[abs(trail.back())] = 0; trail.pop_back(); }
    qhead = sz;
}

// add clause to database at top level (after it has been justified)
static void add_clause(vector<int> c) {
    // remove duplicate literals; detect tautology
    vector<int> d;
    for (int l : c) {
        bool dup = false;
        for (int m : d) { if (m == l) dup = true; if (m == -l) return; }  // tautology: ignore
        if (!dup) d.push_back(l);
    }
    if (top_conflict) return;
    // choose watches: move non-false literals to front
    size_t nf = 0;
    for (size_t k = 0; k < d.size(); k++) if (value(d[k]) != -1) swap(d[nf++], d[k]);
    if (d.empty() || nf == 0) {
        // all literals false at top level (or empty clause): conflict unless satisfied
        top_conflict = true; return;
    }
    if (d.size() == 1 || nf == 1) {
        if (d.size() >= 2) {
            int cid = clauses.size();
            clauses.push_back(d);
            store(cid);
            watches[li(clauses[cid][0])].push_back(cid);
            watches[li(clauses[cid][1])].push_back(cid);
        }
        if (value(d[0]) == 0) {
            assign(d[0]);
            if (propagate()) top_conflict = true;
        }
        return;
    }
    int cid = clauses.size();
    clauses.push_back(d);
    store(cid);
    watches[li(clauses[cid][0])].push_back(cid);
    watches[li(clauses[cid][1])].push_back(cid);
}

static bool rup(const vector<int>& c) {
    if (top_conflict) return true;
    size_t sz = trail.size();
    for (int l : c) {
        int v = value(l);
        if (v == 1) { backtrack(sz); return true; }   // already satisfied at top level -> implied
        if (v == 0) assign(-l);
    }
    bool confl = propagate();
    backtrack(sz);
    return confl;
}

// ---- strict parsing (revised after adversarial review, session 1) ----
// Both files are read as token streams; clauses may span lines.  Any token
// that is not a decimal integer in range (or 'd' at the start of a proof
// clause) is a PARSE ERROR (exit code 2, never "VERIFIED").  CNF: comment
// lines start with 'c'; exactly one header "p cnf V C"; literals must satisfy
// 1 <= |lit| <= V; the number of clauses must equal C; a clause left open at
// end of file is an error.

static void parse_error(const char* what, const string& tok) {
    printf("PARSE ERROR: %s (token '%s')\n", what, tok.c_str());
    exit(2);
}

static bool parse_int(const string& tok, long& out) {
    if (tok.empty() || tok.size() > 11) return false;
    size_t i = (tok[0] == '-') ? 1 : 0;
    if (i == tok.size()) return false;
    for (size_t k = i; k < tok.size(); k++) if (tok[k] < '0' || tok[k] > '9') return false;
    out = strtol(tok.c_str(), nullptr, 10);
    return labs(out) < (1L << 30);
}

int main(int argc, char** argv) {
    if (argc < 3) { fprintf(stderr, "usage: %s formula.cnf proof.drat\n", argv[0]); return 2; }
    ensure_var(1);
    ifstream cnf(argv[1]);
    if (!cnf) parse_error("cannot open CNF", argv[1]);
    string line, tok;
    vector<int> c; bool del;
    long ncl = 0, hv = -1, hc = -1;
    vector<int> cur;
    while (getline(cnf, line)) {
        size_t p = line.find_first_not_of(" \t\r");
        if (p == string::npos) continue;
        if (line[p] == 'c') continue;
        istringstream ss(line);
        if (line[p] == 'p') {
            string a, b, v, cc, extra;
            ss >> a >> b >> v >> cc;
            long lv, lc;
            if (hv >= 0 || a != "p" || b != "cnf" || !parse_int(v, lv) || !parse_int(cc, lc) || lv < 0 || lc < 0 || (ss >> extra))
                parse_error("bad or duplicate header", line);
            hv = lv; hc = lc; ensure_var(hv > 0 ? hv : 1);
            continue;
        }
        if (hv < 0) parse_error("clause before header", line);
        while (ss >> tok) {
            long x;
            if (!parse_int(tok, x)) parse_error("non-integer token in CNF", tok);
            if (x == 0) { add_clause(cur); cur.clear(); ncl++; continue; }
            if (labs(x) > hv) parse_error("literal exceeds declared variable count", tok);
            cur.push_back((int)x);
        }
    }
    if (hv < 0) parse_error("missing header", "");
    if (!cur.empty()) parse_error("unterminated clause at end of CNF", "");
    if (ncl != hc) parse_error("clause count differs from header", to_string(ncl));
    // top-level propagation of the original formula (add_clause already propagates units)
    if (!top_conflict && propagate()) top_conflict = true;
    fprintf(stderr, "read %ld clauses, %d vars\n", ncl, nvars);
    ifstream prf(argv[2]);
    if (!prf) parse_error("cannot open proof", argv[2]);
    long nl = 0, nd = 0, ndel_applied = 0;
    c.clear(); del = false;
    bool started = false;
    while (!top_conflict && (prf >> tok)) {
        if (tok == "d") {
            if (started) parse_error("'d' inside a proof clause", tok);
            del = true; started = true; continue;
        }
        long x;
        if (!parse_int(tok, x)) parse_error("non-integer token in proof", tok);
        if (x != 0) { ensure_var((int)labs(x)); c.push_back((int)x); started = true; continue; }
        // end of a proof clause
        if (del) { nd++; if (delete_clause(c)) ndel_applied++; }
        else {
            nl++;
            if (!rup(c)) {
                printf("FAILED: lemma %ld is not RUP\n", nl);
                return 1;
            }
            add_clause(c);
        }
        c.clear(); del = false; started = false;
    }
    if (!top_conflict && started) parse_error("unterminated clause at end of proof", "");
    if (top_conflict) {
        printf("VERIFIED: formula is unsatisfiable (%ld lemmas checked, %ld of %ld deletions applied)\n", nl, ndel_applied, nd);
        return 0;
    }
    printf("FAILED: proof ended without deriving the empty clause (%ld lemmas)\n", nl);
    return 1;
}
