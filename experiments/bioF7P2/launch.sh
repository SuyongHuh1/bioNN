set -euo pipefail
ulimit -s 32768
mkdir states replay
python3 build.py
g++ -O3 -std=c++17 replay.cpp -o train
seq 103000 103063 | xargs -P8 -n1 bash -c './train "$0" >replay/$0.csv || exit 255'
cat replay/*.csv >actual.csv
cmp actual.csv ref.csv
