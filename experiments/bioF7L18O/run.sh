#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
(cd ../bioF7L18M && sha256sum -c SHA256SUMS)
(cd ../bioF7L18N && sha256sum -c SHA256SUMS)
python3 solve.py >solver.txt
python3 verify.py >summary.txt
sha256sum -c SHA256SUMS
