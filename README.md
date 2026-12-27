# A Hadamard matrix of order 3452

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25674784.svg)](https://doi.org/10.5281/zenodo.25674784)

This repository gives an explicit matrix $H \in \{-1, 1\}^{3452 \times 3452}$ with $H H^{\mathsf{T}} = H^{\mathsf{T}} H = 3452 I_{3452}$.

Order $3452 = 4 \cdot 863$ is listed as the smallest open order up to 10,000 in Table 5 of Egan, Kotsireas, London, and Ó Catháin (*Recent progress in the construction of Hadamard matrices*, arXiv:2610.27175v3, 13 December 2026). That table lists 61 open orders starting at $3452$; the next smallest entry is $3628 = 4 \cdot 907$. This is an existence result for order 3452 and makes no claim about matrix inequivalence.

The construction places four cyclic sign words of length 858 in a Goethals-Seidel array of size 3432 and surrounds it with a border of width 20. The PDF note is in [paper/hadamard-3452.pdf](paper/hadamard-3452.pdf), and releases are permanently archived on Zenodo at [doi:10.5281/zenodo.25674784](https://doi.org/10.5281/zenodo.25674784).

## Check the matrix directly

Decompress `H3452.txt.gz` (102 KB compressed, 11.9 MB uncompressed, 3452 lines of 3452 ASCII `+`/`-` signs) and check it without reading the certificate:

```bash
gzip -dk H3452.txt.gz
python3 verify.py H3452.txt
```

`verify.py` checks the dimensions and alphabet, then computes the Hamming distance of all 5,956,426 distinct row pairs (each equals 1726).

An independent C++17 check multiplies the integer entries directly for both $H H^{\mathsf{T}}$ and $H^{\mathsf{T}} H$:

```bash
c++ -O3 -std=c++17 verify_dense.cpp -o verify_dense
./verify_dense H3452.txt
```

## Reconstruct from the certificate

All Python scripts use only the standard library. Leave assertions enabled:

```bash
python3 check_equations.py
python3 construct.py
python3 verify.py H3452.txt
```

`check_equations.py` checks the length-78 and length-66 projections plus the 12 linear and 12 quadratic residuals from `core.txt`. `construct.py` expands `certificate.json` into `core.txt` and `H3452.txt`, verifies all 858 periodic autocorrelations, and checks the width-20 frames and order-20 corner.

## Optional search replay

```bash
python3 search/replay.py
```

The replay compiles `search/lift.cpp` with `c++ -O3 -std=c++17`, enumerates 588 projections, recovers the winning projection at index 422 (agreeing with `projection.txt`), and verifies all four coordinate-equivalent cores. The optional frame search compiles and runs with:

```bash
c++ -O3 -std=c++17 search/frame.cpp -o frame
./frame 2
```

## Rebuild everything

To verify the equations, reconstruct `H3452.txt`, confirm its SHA-256 checksum matches both `H3452.txt.gz` and the original archive, run both matrix verifiers, replay the search, regenerate metrics/tables/figures, and compile the PDF:

```bash
sh run_all.sh
```

## Repository layout

- `H3452.txt.gz`: gzip-compressed full matrix (SHA-256 of uncompressed `H3452.txt`: `45d381ae315ef710c76819a8b53c83008f6bc9cd8b04371a08017710606424bd`)
- `certificate.json`, `core.txt`, `projection.txt`: compact masks, four length-858 words, and length-78 projection
- `check_equations.py`, `construct.py`, `verify.py`, `verify_dense.cpp`: reconstruction and verification code
- `search/`: `project.py`, `replay.py`, `frame.cpp`, `lift.cpp`
- `scripts/build_metrics.py`: computes `paper/metrics.json`, `paper/macros.tex`, and `paper/tables/*.tex` from the certificate
- `figures/`: `figstyle.py`, `make_figures.py`, and vector PDF/PNG figures
- `paper/`: `main.tex`, `macros.tex`, `tables/`, and compiled `hadamard-3452.pdf`
- `SHA256SUMS.orig`: original checksum manifest from the source archive
- `run_all.sh`: single driver script for verification, figures, and PDF build

## Use of AI

AI coding and math agents assisted with the combinatorial search for the four-word core and border, wrote verification scripts, and drafted the note. All equations, checksums, and both Gram matrices were checked deterministically with the included Python and C++ programs, and the author reviewed the certificate, proof, and manuscript.
