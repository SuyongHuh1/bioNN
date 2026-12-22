set -euo pipefail
ulimit -s 32768
mkdir replay
sed '/  static G b;for(int m:/,$d' original.cpp >replay/source.cpp
printf '}\n}\n' >>replay/source.cpp
g++ -std=c++17 -O3 replay/source.cpp -o replay/a
seq 99000 99063 | xargs -P8 -n1 bash -c 'replay/a "$0" .0625 0 3 512 6 >replay/$0.csv || exit 255'
cat replay/*.csv >replayed.csv
cmp ref.csv replayed.csv
