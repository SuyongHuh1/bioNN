#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
(cd ../bioF7L18M && sha256sum -c SHA256SUMS)
python3 learn.py
python3 report.py >summary.txt
python3 verify.py >verify.txt
python3 extend.py >extended.txt
python3 plot.py
sha256sum -c SHA256SUMS
