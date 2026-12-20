set -eu
cd "$(dirname "$0")"
python build.py
g++ -std=c++17 -O3 -march=native replay.cpp -o replay
pids=""
for d in 4 8 12 20; do ./replay "$2" "$3" $d "$1" > "r${1}_$d.csv" & pids="$pids $!"; done
for p in $pids; do wait "$p"; done
python report.py "$1"
