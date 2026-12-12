# Metric bases of Cₙ(2,3) and counting resolving sets in circulant graphs

Computational materials accompanying the work of Xiangze Sun.

This repository contains the Python and C++ implementations, reference tables, and 18 SMT-LIB queries used to check the constructions and counts. The vertex labels run from 0 through n−1. A rooted set contains vertex 0. Multiply the number of rooted resolving k-sets by n/k to obtain the total.

## Quick check

Use Python 3.10 or later with assertions enabled. Run these commands from the repository root. Only the Python standard library is needed for this part.

```bash
sha256sum -c SHA256SUMS
python3 landmarks.py 7 9 10 14 22 301 302 303 1000000000000
python3 verify.py --last 33
python3 check_join.py
python3 check_cli.py
```

The first command checks the downloaded files on Linux. The second returns one JSON object per order, including a basis, counts and an exact success probability. The short run of `verify.py` deliberately reports `PARTIAL PASS`.

## Reproduce the tables

Use a working copy. The commands below leave the reference CSV files in place and write new results under `results/`. The file `circulants.tex` contains only the verbatim Python routine from Section 5.1, the sole input block that `printed.py` reads from the typesetting source. Keep it alongside the script.

```bash
mkdir -p results
python3 verify.py --csv results/counts.csv > results/verify.log
cmp counts.csv results/counts.csv
python3 printed.py > results/printed.log
g++ -O3 -std=c++17 crosscheck.cpp -o results/crosscheck
./results/crosscheck > results/crosscheck.csv
cmp crosscheck.csv results/crosscheck.csv
python3 check_join.py > results/join.log
python3 check_cli.py > results/cli.log
```

| Check | Expected result |
| --- | --- |
| `verify.py` | Breadth-first enumeration tests 703 gap triples through order 29 and 382,313,840 rooted four-set candidates through order 311. The 305 data rows match `counts.csv`. |
| `printed.py` | The supplied code extract matches the transcription and reproduces all 305 rooted four-set counts. |
| `crosscheck.cpp` | An independent computation using analytic distances and bit sets reproduces the 354 data rows in `crosscheck.csv`. |
| `check_join.py` | The tables agree through 311. All 49 further four-set counts through 360 agree with the formula. The rooted triple counts also agree. |
| `check_cli.py` | Every proposed basis resolves and the dimensions and counts agree through order 360. |

In `counts.csv`, the column `rooted_polynomial` evaluates the formula even below its guaranteed range. A value of 1 in `exception` marks a discrepancy. The final exception is 33. The 24 interpolation inputs run from 288 through 311. The degree and onset bounds proved in the paper justify using four evaluations per residue.

## Unbounded integer checks

The package versions are pinned in `requirements.txt`. Run the following from the same directory.

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
mkdir -p results
python3 project.py > results/project.log
python3 check_witnesses.py > results/vectors.log
python3 logic.py --emit results/smt > results/logic.log
diff -r smt results/smt
python3 replay.py > results/replay.log
sha256sum -c reference-output.sha256
```

| Check | Expected result |
| --- | --- |
| `project.py` | The islpy projection verifies both inclusions for the family of resolving triples, covering all 27 residue charts for n ≥ 7. |
| `check_witnesses.py` | All 12 parameter cases for the distance vectors in Section 2.1 pass. |
| `logic.py` | Z3 finds all 18 counterexample queries unsatisfiable. There are three checks per residue for n = 6q+r with q ≥ 5. |
| `replay.py` | cvc5 replays the supplied `smt/` files with an exhaustive split into 114 unsatisfiable subqueries. |

The eight expected output digests in `reference-output.sha256` let readers compare locally generated output with the reference runs. Text formatting can depend on versions and the platform. The original calculations used Python 3.12.16. A comparison of the numerical tables and solver conclusions is useful even if a text digest differs.

The integer checks exclude counterexamples to the encoded conditions. They depend on the encodings and solvers. The general counting theorem has a mathematical proof in the paper and is outside the scope of these computational checks.

## Preparation

OpenAI ChatGPT contributed to the research arguments, manuscript and verification code. The author is responsible for the work and its supporting material.

