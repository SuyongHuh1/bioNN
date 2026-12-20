set -eu
g++ -O3 -march=native -std=c++17 run.cpp -o run
(cd dev; for i in 24000 24001;do timeout 900 ../run "$i" >"$i.csv";done)
python3 verify.py
sha256sum run.cpp verify.py plan.md launch.sh ../bioE3/*.h ../bioE3/main.cpp > frozen.sha256
cd confirm
seq 25000 25031|xargs -P8 -n1 sh -c 'timeout 900 ../run "$1" >"$1.csv" 2>"$1.err"' _
