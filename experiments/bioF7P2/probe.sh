set -euo pipefail
ulimit -s 32768
cmp ref.csv actual.csv
mkdir raw
g++ -O3 -std=c++17 probe.cpp -o probe
seq 103000 103063 | xargs -P8 -n1 bash -c './probe "$0" >raw/$0.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
