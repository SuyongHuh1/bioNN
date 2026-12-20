set -eu
cd "$(dirname "$0")"
g++ -O3 -march=native -std=c++17 aw.cpp -o aw
for d in 1 4 8 12 20; do
 (for k in 0 16 32 48 64;do ./aw "$d" "$k" > "r_${d}_${k}.csv";done) &
done
wait
python summary.py
