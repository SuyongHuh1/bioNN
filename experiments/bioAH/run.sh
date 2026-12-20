set -eu
cd "$(dirname "$0")"
g++ -std=c++17 -O3 -march=native "$1.cpp" -o "$1"
pids=""
for d in 4 8 12 20; do ./"$1" "$2" "$3" $d > "$1$d.csv" & pids="$pids $!"; done
for p in $pids; do wait "$p"; done
python report.py "$1"
