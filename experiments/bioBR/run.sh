set -eu
cd "$(dirname "$0")"
g++ -std=c++17 -O3 br.cpp -o br
for i in {0..7}; do ./br $i & done
wait
python report.py
