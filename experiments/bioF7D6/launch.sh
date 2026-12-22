set -euo pipefail
g++ -O3 -std=c++17 run.cpp -o run
./run 84000 84002 dev >dev.csv
grep '^R' dev.csv >r1
test "$(wc -l <r1)" = 8
if test -f ref.csv; then cmp r1 ref.csv; else grep -E '^R,8400[01],0,[01],(dup16|div16),' ../bioF7D5/raw/84000.csv >ref.csv;cmp r1 ref.csv;fi
./run 84030 84031 dev >sample.csv
mkdir raw
seq 85000 2 85062 | xargs -n1 -P 4 bash -c './run "$0" "$(($0+2))" >raw/$0.csv || exit 255'
sha256sum raw/*.csv sample.csv >hashes.txt
