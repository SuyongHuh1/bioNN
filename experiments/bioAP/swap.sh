set -eu
cd "$(dirname "$0")"
python swap.py
g++ -O3 -std=c++17 -march=native swap.cpp -o swap
echo 'd,seed,f,i,j,disabled,gain_i,gain_j,gain_pair' > swaps.csv
for d in 4 8 12 20; do for f in 8 16 32; do ./swap 2300 24 $d $f 2>>swaps.csv |cmp - "ao${d}_$f.csv"; done; done
