set -euo pipefail
r=$(mktemp -d ../repeatMXXXXXXXX)
cp run.cpp launch.sh verify.py plan.md binary.py models.py observations.sha256 "$r/"
(cd "$r"; bash launch.sh; mkdir small; OPENBLAS_NUM_THREADS=1 python3 models.py; python3 binary.py small/binary.csv; sha256sum -c observations.sha256 >checked;wc -l checked)
for f in small/*.csv; do diff -q "$f" "$r/$f";done
