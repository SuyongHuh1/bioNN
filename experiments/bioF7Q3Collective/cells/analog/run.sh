set -eu
cd "$(dirname "$0")"
(cd ../.. && python3 build.py)
g++ -O3 -std=c++17 analog.cpp -o analog
for i in 0 1 2 3 4 5 8;do ./analog "$i" "$1" "$2" > "$1-$i.dat" & done
wait
python3 analyze.py "$1" "$2"
