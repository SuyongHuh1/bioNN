set -euo pipefail
python3 instrument.py
g++ -O3 -std=c++17 run.cpp -o run
mkdir replay confirm
(cd replay
seq 85000 2 85062 | xargs -n1 -P 4 bash -c '../run "$0" "$(($0+2))" >$0.csv || exit 255'
sed -n 's,  raw/,  ,p' ../../bioF7D6/hashes.txt | sha256sum -c - >verified.txt
test "$(wc -l <verified.txt)" = 32)
(cd confirm
seq 86000 2 86062 | xargs -n1 -P 4 bash -c '../run "$0" "$(($0+2))" >$0.csv || exit 255')
sha256sum {replay,confirm}/*.{csv,trace} >hashes.txt
