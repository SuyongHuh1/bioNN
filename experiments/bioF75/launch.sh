set -euo pipefail
set -C
mkdir dev raw
g++ -std=c++17 -O3 -march=native -I../bioE3 run.cpp -o run
for s in 33000 33001;do ./run "$s" >dev/"$s.csv";done
python3 verify.py
sha256sum plan.md observe.inc run.cpp launch.sh verify.py ../bioE3/*.h >frozen.sha256
seq 39000 39127|xargs -P8 -n1 bash -Cec 'timeout 900 ./run "$1" >raw/"$1.csv" 2>raw/"$1.err"' _
