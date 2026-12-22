set -eu
mkdir raw
g++ -O3 -std=c++17 run.cpp -o run
./run 83000 83004 > dev.csv
sha256sum -c dev.sha256
seq 84000 8 84248 | xargs -n1 -P 4 bash -c './run "$0" "$(($0+8))" >raw/$0.csv || exit 255'
sha256sum raw/*.csv >raw.sha256
python3 analysis.py >summary.txt
