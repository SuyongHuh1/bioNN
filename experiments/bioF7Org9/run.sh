#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
(cd ../bioF7Org8 && sha256sum -c SHA256SUMS)
python3 report.py >summary.txt
python3 audit.py >audit.txt
sha256sum -c SHA256SUMS
