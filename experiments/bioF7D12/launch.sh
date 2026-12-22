set -euo pipefail
python3 build.py
g++ -std=c++17 -O3 run.cpp -o run
./run 85000 85002 dev >dev.csv
awk -F, '$3==0 {print "H,"$2","$4","$7","$8","$11}' ../bioF7D11/ref.csv | cmp - dev.csv
mkdir raw
seq 88000 4 88060 | xargs -P 4 -n1 bash -c './run "$0" "$(($0+4))" >raw/$0.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
