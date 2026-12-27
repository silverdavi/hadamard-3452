#!/bin/sh
set -eu

EXPECTED_H_SHA="45d381ae315ef710c76819a8b53c83008f6bc9cd8b04371a08017710606424bd"

echo "==> 1. Checking compressed equations and projections"
python3 check_equations.py

echo "==> 2. Reconstructing H3452.txt from certificate.json"
python3 construct.py

echo "==> 3. Checking SHA-256 of reconstructed and gzipped H3452.txt"
ACTUAL_H_SHA="$(shasum -a 256 H3452.txt | awk '{print $1}')"
GZIP_H_SHA="$(gzip -dc H3452.txt.gz | shasum -a 256 | awk '{print $1}')"
test "$ACTUAL_H_SHA" = "$EXPECTED_H_SHA"
test "$GZIP_H_SHA" = "$EXPECTED_H_SHA"
echo "SHA-256 OK: $ACTUAL_H_SHA"

echo "==> 4. Verifying all row pairs (Python bit-packed XOR)"
python3 verify.py H3452.txt

echo "==> 5. Verifying H H^T and H^T H (C++17 exact integer)"
c++ -O3 -std=c++17 verify_dense.cpp -o verify_dense
./verify_dense H3452.txt
rm -f verify_dense

echo "==> 6. Replaying the winning search branch"
python3 search/replay.py

echo "==> 7. Rebuilding metrics, macros, and tables"
python3 scripts/build_metrics.py

echo "==> 8. Generating figures"
MPL_PY="${MPL_PYTHON:-python3}"
if "$MPL_PY" -c "import matplotlib" 2>/dev/null; then
  "$MPL_PY" figures/make_figures.py
else
  echo "Skipping figure regeneration (matplotlib not found in $MPL_PY; set MPL_PYTHON to regenerate)."
fi

echo "==> 9. Compiling paper/hadamard-3452.pdf"
(cd paper && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex && cp main.pdf hadamard-3452.pdf)

echo "ALL CHECKS PASSED."
