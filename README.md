# Sharp Noisy Pair-Sum Recovery

Exact nonadaptive query complexity for recovering bounded integer vectors from noisy pair sums when their total is known. This repository contains theorem statements, mathematical proofs, graph constructions and reproducible finite checks.

## Main theorem

Fix an integer (t≥2), let (a=t+1) and (d=2a+1). For all sufficiently large (n) and all integer alphabet bounds (B≥1), write
```text
m0 = ceil(a(a+1)n/d)
q  = d*m0 - a(a+1)n
M  = m0 + [q ≤ a−2 and B ≥ (n−4q)/d − 1].
```
Here (M) is the minimum number of queries that tolerate (t) arbitrary replacements. For real inputs the alphabet test is omitted. A fixed seed per required residue, followed by deterministic graph expansion, gives optimal graphs for all subsequent sizes in that residue. The proof does not give a simple explicit starting size (N(t)).

## Proofs and reproducibility

- [General theorem: all residues for fixed t ≥ 2](proofs/universal-zh.md)
- [Divisible orders: exact formula for every r ≥ 1 and t ≥ 2](proofs/divisible-zh.md)
- [One error, all residues for n ≥ 20](modulo5/proof-zh.md)
- [Two errors, all residues for n ≥ 21](modulo7/proof-zh.md)
- [Three errors, two residue classes with explicit small seeds](modulo9/proof-zh.md)
- [Lean lemmas](Core.lean), [additional Lean lemmas](ExactCore.lean), and [the 21-point, 37-query example](n21-m37.csv)

The mathematical arguments are in the proof documents. Lean checks local lemmas, not the full main theorem. The Python and C++ checkers validate fixed seeds and/or finite cases. Run the commands in the relevant directory (compilers: Python 3 and C++17; Lean toolchain pinned in this repository).

```sh
lean Core.lean
lean ExactCore.lean
python3 check.py
(cd modulo5 && python3 check_modulo5.py)
(cd modulo7 && g++ -O3 -std=c++17 verify_mod7.cpp -o /tmp/verify_mod7 && /tmp/verify_mod7)
(cd modulo9 && python3 pair_sum_mod9.py --verify)
```

Related foundations include [Yang et al. on minimum edge–degree](https://doi.org/10.1016/j.dam.2013.10.028) and [Greenhill–McKay–Wang on bipartite degree sequence enumeration](https://doi.org/10.1016/j.jcta.2005.03.005). The repository records the derivations and their scope; it makes no claim of verified priority.
