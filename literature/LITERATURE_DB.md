# Literature Database

**Verification column legend**

* `WS` — existence, authors, title and venue confirmed by a web search in a
  research session (date given in RESEARCH_LOG.md).
* `BK` — from background knowledge of the field; standard, widely cited
  result, but the bibliographic details (pages, exact year of journal version)
  have **not** been re-checked in this project yet. Re-verify before citing in
  any formal write-up.

Network note (session 1): `export.arxiv.org` and `api.semanticscholar.org`
were blocked by the environment's network policy; web search worked.

## Foundations

| # | Reference | Result used | Relation to this project | Ver. |
|---|---|---|---|---|
| F1 | S. A. Cook, "The complexity of theorem-proving procedures", STOC 1971 | SAT is NP-complete | Definitions | BK |
| F2 | L. A. Levin, "Universal sequential search problems", Probl. Peredachi Inf. 9(3), 1973 | Independent NP-completeness; universal search | Definitions | BK |
| F3 | R. M. Karp, "Reducibility among combinatorial problems", 1972 | 21 NP-complete problems | Definitions | BK |
| F4 | R. E. Ladner, "On the structure of polynomial time reducibility", J. ACM 22(1), 1975 | NP-intermediate problems exist if P ≠ NP | Hard ≠ NP-complete | BK |
| F5 | S. Arora, B. Barak, *Computational Complexity: A Modern Approach*, CUP 2009 | Textbook | Reference | BK |
| F6 | S. Jukna, *Boolean Function Complexity: Advances and Frontiers*, Springer 2012 | Textbook (circuits, formulas, KW games) | Reference | BK |
| F7 | A. Wigderson, *Mathematics and Computation*, Princeton UP 2019 | Survey | Reference | BK |
| F8 | S. Aaronson, "P =? NP", in *Open Problems in Mathematics*, Springer 2016 | Survey of approaches and barriers | Roadmap input | BK |

## Barriers

| # | Reference | Result | Relation | Ver. |
|---|---|---|---|---|
| B1 | T. Baker, J. Gill, R. Solovay, "Relativizations of the P =? NP question", SIAM J. Comput. 4(4), 1975 | Oracles with P^A = NP^A and P^B ≠ NP^B | Relativization barrier | BK |
| B2 | A. A. Razborov, S. Rudich, "Natural proofs", J. Comput. Syst. Sci. 55(1), 1997 (STOC 1994) | No natural proofs vs P/poly if PRFs exist | Natural proofs barrier | BK |
| B3 | S. Aaronson, A. Wigderson, "Algebrization: a new barrier in complexity theory", ACM TOCT 1(1), 2009 (STOC 2008) | Arithmetization techniques algebrize; insufficient for P vs NP | Algebrization barrier | BK |
| B4 | L. Chen, S. Hirahara, I. C. Oliveira, J. Pich, N. Rajgopal, R. Santhanam, "Beyond natural proofs: hardness magnification and locality", ITCS 2020; J. ACM 2022 | Locality barrier | Magnification approaches | BK |
| B5 | S. Fiorini, S. Massar, S. Pokutta, H. R. Tiwary, R. de Wolf, "Exponential lower bounds for polytopes in combinatorial optimization", J. ACM 62(2), 2015 (STOC 2012) | TSP/cut polytopes have exponential extension complexity | Refutes LP-based P = NP claims | BK |
| B6 | T. Rothvoß, "The matching polytope has exponential extension complexity", J. ACM 64(6), 2017 (STOC 2014) | Even matching polytope (P) needs exponential LPs | Same | BK |
| B7 | P. Bürgisser, C. Ikenmeyer, G. Panova, "No occurrence obstructions in geometric complexity theory", J. AMS 32, 2019 (FOCS 2016) | Occurrence obstructions fail in GCT | GCT status | BK |

## Circuit lower bounds

| # | Reference | Result | Relation | Ver. |
|---|---|---|---|---|
| C1 | C. E. Shannon, "The synthesis of two-terminal switching circuits", Bell Syst. Tech. J. 28, 1949 | Most functions need ~2^n/n size | Counting | BK |
| C2 | C. P. Schnorr, "Zwei lineare untere Schranken für die Komplexität Boolescher Funktionen", Computing 13, 1974 | XOR_n needs 3(n−1) gates over U₂ (also 2n−O(1) bounds over B₂) | **Reproduced computationally for n ≤ 4 (see A1)** | WS (secondary sources) |
| C3 | N. Blum, "A Boolean function requiring 3n network size", TCS 28, 1984 | 3n − o(n) over B₂ | Frontier context | WS |
| C4 | M. G. Find, A. Golovnev, E. A. Hirsch, A. S. Kulikov, "A better-than-3n lower bound for the circuit complexity of an explicit function", FOCS 2016 (ECCC TR15-166) | (3 + 1/86)n − o(n) | Frontier | WS |
| C5 | J. Li, T. Yang, "3.1n − o(n) circuit lower bounds for explicit functions", STOC 2022 (ECCC TR21-023) | 3.1n − o(n) for affine dispersers | Current frontier (a 3.5n claim by Mishra–Santhanam was mentioned in search results but is **unverified**) | WS |
| C6 | A. A. Razborov, "Lower bounds on the monotone complexity of some Boolean functions", Soviet Math. Dokl. 31, 1985 | Superpolynomial monotone bound for CLIQUE | Restricted model | BK |
| C7 | N. Alon, R. Boppana, "The monotone circuit complexity of Boolean functions", Combinatorica 7(1), 1987 | Exponential monotone bound | Restricted model | BK |
| C8 | M. Furst, J. Saxe, M. Sipser, "Parity, circuits, and the polynomial-time hierarchy", Math. Syst. Theory 17, 1984; M. Ajtai, Ann. Pure Appl. Logic 24, 1983 | PARITY ∉ AC⁰ | Restricted model | BK |
| C9 | J. Håstad, "Almost optimal lower bounds for small depth circuits", STOC 1986 | Switching lemma; exp(n^{1/(d−1)}) | Restricted model | BK |
| C10 | A. A. Razborov 1987 (Mat. Zametki 41); R. Smolensky, STOC 1987 | MAJ ∉ AC⁰[p] | Restricted model | BK |
| C11 | R. Williams, "Nonuniform ACC circuit lower bounds", J. ACM 61(1), 2014 (CCC 2011) | NEXP ⊄ ACC⁰ via algorithms | Non-natural technique | BK |
| C12 | C. Murray, R. Williams, "Circuit lower bounds for nondeterministic quasi-polytime", STOC 2018 | NQP ⊄ ACC⁰ | Same | BK |
| C13 | R. Williams, "Improving exhaustive search implies superpolynomial lower bounds", STOC 2010 / SICOMP 2013 | Algorithms-to-lower-bounds connection | Roadmap A4 | BK |

## Formula complexity and KRW

| # | Reference | Result | Relation | Ver. |
|---|---|---|---|---|
| K1 | M. Karchmer, A. Wigderson, "Monotone circuits for connectivity require super-logarithmic depth", SIAM J. Discrete Math. 3(2), 1990 (STOC 1988) | D(f) = CC(KW_f) | Basis of A2 | BK |
| K2 | M. Karchmer, R. Raz, A. Wigderson, "Super-logarithmic depth lower bounds via the direct sum in communication complexity", Computational Complexity 5, 1995 | KRW conjecture; implies P ⊄ NC¹ | Core of A2 | WS (via secondary sources) |
| K3 | J. Edmonds, R. Impagliazzo, S. Rudich, J. Sgall, "Communication complexity towards lower bounds on circuit depth", Computational Complexity 10, 2001; J. Håstad, A. Wigderson, "Composition of the universal relation", 1993 | Universal-relation composition | Known special case | BK |
| K4 | D. Gavinsky, O. Meir, O. Weinstein, A. Wigderson, "Toward better formula lower bounds: an information complexity approach to the KRW composition conjecture", STOC 2014 (ECCC TR13-190); SIAM J. Comput. 46(1), 2017 (subtitle "the composition of a function and a universal relation") | f ⋄ U composition | Known special case | WS |
| K5 | J. Håstad, "The shrinkage exponent of De Morgan formulas is 2", SIAM J. Comput. 27(1), 1998 | n^{3−o(1)} formula lower bound; implies KRW-type bound for f ∘ XOR | Known special case (inner XOR) | WS (secondary) |
| K6 | A. Tal, "Shrinkage of De Morgan formulae by spectral techniques", FOCS 2014 | Tighter shrinkage | Context | BK |
| K7 | I. Dinur, O. Meir, "Toward the KRW composition conjecture: cubic formula lower bounds via communication complexity", CCC 2016; Computational Complexity 2018 | KW-game proof of f ⋄ XOR-type bounds | Context | BK |
| K8 | S. de Rezende, O. Meir, J. Nordström, T. Pitassi, R. Robere, "KRW composition theorems via lifting", FOCS 2020 | Monotone KRW for some inner functions | Context | WS (search hit arXiv 2007.02740) |
| K9 | O. Meir, "Toward better depth lower bounds: a KRW-like theorem for strong composition", FOCS 2023; arXiv:2306.00615; SIAM J. Comput. (DOI 10.1137/23M158615X) | KRW variant for "strong composition"; isolates the direct-sum obstacle | Most recent framing of A2 | WS |
| K10 | N. Chukhin, A. S. Kulikov, I. Mihajlin, "Toward better depth lower bounds: strong composition of XOR and a random function", STACS 2025; arXiv:2410.10189 | Strong composition results | Most recent | WS |
| K11 | Uniqueness of read-once formulas (a read-once function has a unique read-once formula up to commutativity and associativity, i.e. a unique alternating AND/OR tree). Standard references: V. A. Gurvich, "On repetition-free Boolean functions", Uspekhi Mat. Nauk 32(1), 1977; M. Karchmer, N. Linial, I. Newman, M. Saks, A. Wigderson, "Combinatorial characterization of read-once formulae", Discrete Math. 114, 1993; M. C. Golumbic, V. Gurvich, "Read-once functions", in Y. Crama, P. L. Hammer (eds.), *Boolean Functions*, Cambridge Univ. Press, 2011 | Read-once uniqueness | Used in Lemma R and Lemma K (A2b) and in `h1_readonce8.py` | BK (bibliographic details from memory; not re-verified) |
| K11 | V. M. Khrapchenko, Mat. Zametki 9(1), 1971 | L(f) ≥ \|E(A,B)\|²/(\|A\|\|B\|); L(XOR_n) ≥ n² | Implemented in `tools/khrapchenko.py`; gives D(XOR₆) ≥ 6 rigorously (settles the XOR₂∘XOR₃ composition case where SAT times out) | BK |
| K13 | arXiv:2611.36230, "Solving One of Many Instances Is Almost as Hard as Solving One" (authors not retrieved) | Search snippet: "for two instances, the formula depth can decrease by at most log n + O(1)" | Possibly closely related to H1 / KW games of AND/OR compositions. **Content NOT read** (arxiv.org blocked; title/claim known only from a search-engine snippet). Must be read before any novelty claim about H1 | unverified |
| K12 | P. M. Spira, 1971 | D(f) = O(log L(f)) | Depth/size relation | BK |

## Exact synthesis / computational circuit complexity

| # | Reference | Result | Relation | Ver. |
|---|---|---|---|---|
| E1 | D. E. Knuth, *TAOCP* Vol. 4A, §7.1.2, 2011 | Exact B₂ costs of all 4-input functions (222 NPN classes, max 7) | **Our n = 4 B₂ table reproduces the published partial distribution (see A1)** | WS (partial table via EPFL paper) |
| E2 | A. Kojevnikov, A. S. Kulikov, G. Yaroslavtsev, "Finding efficient circuits using SAT-solvers", SAT 2009 | SAT encodings for exact circuit size | Our encoding is in this tradition | BK |
| E3 | M. Soeken et al., "Classifying functions with exact synthesis", ISMVL 2017 | Exact synthesis classification; partial table 2,2,5,20,34,75 for costs 0–5 (n = 4) | Cross-check of our table | WS |
| E4 | R. Cox, "Minimal Boolean formulas" (blog, 2011), with A. Healy | Max min formula size (AND/OR count) over 5-variable functions | Possible future cross-check | WS |
| E5 | U. Brenner, A. Hermann, A. Silvanus, "Constructing depth-optimum circuits for adders and AND-OR paths", arXiv:2012.05550 (Discrete Applied Math., 2022 per search results) | Exponential-time algorithm for optimum-depth AND-OR path circuits; optimum depths for all m ≤ 64; a table reportedly lists optimum depth and optimum size of "strongly depth-optimal formulas" | Our caterpillars `cat_r` are AND-OR paths; their table would cross-check our `D(cat_r)` and possibly give `L_{≤D}(cat_r)`, which decides H1 via Lemma 1′ / T′ (A2b). **Unread** (arxiv.org blocked; thesis host bonndoc.ulb.uni-bonn.de not resolvable in this environment); model (monotone or not) unknown | WS (search snippets only) |
| E6 | S. B. Grinchuk, AND-OR path / adder depth upper bound `log₂ m + log₂ log₂ m + 3` (cited in E5 and in arXiv:1710.08267) | Upper bound on AND-OR path depth | Caterpillars have unbounded depth slack, so H1 for them is never implied by Lemma 1 for large m | WS (secondary citation only) |

## Proof complexity

| # | Reference | Result | Relation | Ver. |
|---|---|---|---|---|
| P1 | S. A. Cook, R. A. Reckhow, "The relative efficiency of propositional proof systems", J. Symb. Logic 44(1), 1979 | NP = coNP iff p-bounded proof system exists | Roadmap A5 | BK |
| P2 | A. Haken, "The intractability of resolution", TCS 39, 1985 | Exponential resolution lower bound for PHP | Restricted model | BK |
