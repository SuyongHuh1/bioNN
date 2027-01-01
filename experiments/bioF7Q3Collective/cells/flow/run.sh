set -eu
cd "$(dirname "$0")"
python3 generate.py
g++ -O3 -std=c++17 flow.cpp -o flow
for m in 0 1 2 3 4 5 6;do ./flow "$m" "$1" "$2" > "$1-$m.dat" & done
wait
python3 score.py "$1" "$2"
