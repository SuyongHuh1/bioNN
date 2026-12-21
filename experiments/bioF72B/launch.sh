set -euo pipefail
set -C
mkdir dev raw
g++ -std=c++17 -O3 -march=native -I../bioE3 run.cpp -o run
(cd dev; for s in 29000 29001;do ../run "$s" verify >"$s.csv";done)
python3 verify.py
sha256sum plan.md run.cpp launch.sh verify.py ../bioE3/*.h >frozen.sha256
cd raw
seq 30000 30255|xargs -P8 -n1 bash -Cec 'timeout 900 ../run "$1" >"$1.csv" 2>"$1.err"' _
