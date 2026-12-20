set -eu
g++ -std=c++17 -O3 -march=native run.cpp -o run
(cd dev; for i in 20800 20801; do timeout 900 ../run "$i" >"$i.csv"; done)
python3 verify.py
sha256sum run.cpp engine.h plan.md launch.sh ../bioE3/*.h ../bioE3/main.cpp >frozen.sha256
cd confirm
seq 24000 24031 |xargs -P8 -n1 sh -c 'timeout 900 ../run "$1" >"$1.csv" 2>"$1.err"' _
