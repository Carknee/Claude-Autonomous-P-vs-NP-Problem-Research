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
//   * Deletion lines are IGNORED.  Keeping more (implied) clauses can only make
//     unit propagation stronger; it never introduces a non-implied clause.
//   * VERIFIED is printed only if unit propagation on D alone (no decisions)
//     reaches a conflict, i.e. D |= empty clause, hence F is unsatisfiable.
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

using namespace std;

static int nvars = 0;
static vector<vector<int>> clauses;          // literals as signed ints
static vector<vector<int>> watches;          // indexed by lit index; clause ids watching that literal
static vector<signed char> val;              // val[var]: 0 unassigned, 1 true, -1 false
static vector<int> trail;
static size_t qhead = 0;
static bool top_conflict = false;

static inline int li(int lit) { return 2 * abs(lit) + (lit < 0); }
static inline int value(int lit) { int v = val[abs(lit)]; return lit > 0 ? v : -v; }
static inline void assign(int lit) { val[abs(lit)] = lit > 0 ? 1 : -1; trail.push_back(lit); }

static void ensure_var(int v) {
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

static bool read_clause_line(const string& line, vector<int>& out, bool& is_del) {
    out.clear(); is_del = false;
    istringstream ss(line);
    string tok;
    bool any = false;
    while (ss >> tok) {
        if (tok == "d") { is_del = true; continue; }
        if (tok == "c" || tok == "p") return false;
        int x = atoi(tok.c_str());
        any = true;
        if (x == 0) return true;
        ensure_var(abs(x));
        out.push_back(x);
    }
    return any;
}

int main(int argc, char** argv) {
    if (argc < 3) { fprintf(stderr, "usage: %s formula.cnf proof.drat\n", argv[0]); return 2; }
    ensure_var(1);
    ifstream cnf(argv[1]);
    string line;
    vector<int> c; bool del;
    long ncl = 0;
    while (getline(cnf, line)) {
        if (line.empty() || line[0] == 'c' || line[0] == 'p') continue;
        if (read_clause_line(line, c, del)) { add_clause(c); ncl++; }
    }
    // top-level propagation of the original formula (add_clause already propagates units)
    if (!top_conflict && propagate()) top_conflict = true;
    fprintf(stderr, "read %ld clauses, %d vars\n", ncl, nvars);
    ifstream prf(argv[2]);
    long nl = 0, nd = 0;
    while (getline(prf, line)) {
        if (top_conflict) break;
        if (!read_clause_line(line, c, del)) continue;
        if (del) { nd++; continue; }
        nl++;
        if (!rup(c)) {
            printf("FAILED: lemma %ld is not RUP\n", nl);
            return 1;
        }
        add_clause(c);
    }
    if (top_conflict) {
        printf("VERIFIED: formula is unsatisfiable (%ld lemmas checked, %ld deletions ignored)\n", nl, nd);
        return 0;
    }
    printf("FAILED: proof ended without deriving the empty clause (%ld lemmas)\n", nl);
    return 1;
}
