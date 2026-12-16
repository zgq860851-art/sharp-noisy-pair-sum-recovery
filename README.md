# Sharp Noisy Pair-Sum Recovery

Exact nonadaptive query complexity for recovering bounded integer vectors from noisy pair sums when their total is known. This repository contains theorem statements, mathematical proofs, graph constructions and reproducible finite checks.

## Main theorem

Fix an integer (t≥2), let (a=t+1) and (d=2a+1). For all sufficiently large (n) and all integer alphabet bounds (B≥1), write
```text
m0 = ceil(a(a+1)n/d)
q  = d*m0 - a(a+1)n
M  = m0 + [q ≤ a−2 and B ≥ (n−4q)/d − 1].
```
Here (M) is the minimum number of queries that tolerate (t) arbitrary replacements. For real inputs the alphabet test is omitted. The original proof uses one seed per required residue and deterministic expansion. The [explicit construction](explicit/proof-zh.md) now gives a sufficient starting size of order t and builds optimal schedules without seed search. The same fixed schedule must work for every possible true total.

## Later results

| Regime | Result | Reproduce |
| --- | --- | --- |
| Large-size threshold | [Explicit linear threshold and deterministic construction](explicit/proof-zh.md). For t ≥ 25, n ≥ 26t+29 suffices; the linear order is necessary. | [Generator](explicit/generate.py) · [example](explicit/example.csv) |
| Dense regime | [Exact counts and parity boundary](dense/proof-zh.md) for t ≥ 31 and t+3 ≤ n ≤ 2t+2. | [Generator](dense/dense.py) · [example](dense/n64-t31.csv) |
| Repetition transitions | [Critical lines](repetition/critical-zh.md) and [the lower strip and upper neighbor](repetition/sides-zh.md) of t = λ(n−2). At n = 33 and λ = 1, tolerating 30, 31, and 32 errors needs 527, 547, and 565 measurements. | [Critical generator](repetition/repeat.py) · [Adjacent generator](repetition/sides.py) |

These exact results do not classify every parameter between successive critical lines. Where an edge table has a `multiplicity` column, it gives the number of measurements of that pair.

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
python3 explicit/generate.py --check
python3 dense/dense.py --verify
python3 repetition/repeat.py --verify
python3 repetition/sides.py --verify
```

Related foundations include [Yang et al. on minimum edge–degree](https://doi.org/10.1016/j.dam.2013.10.028) and [Greenhill–McKay–Wang on bipartite degree sequence enumeration](https://doi.org/10.1016/j.jcta.2005.03.005). The repository records the derivations and their scope; it makes no claim of verified priority.
