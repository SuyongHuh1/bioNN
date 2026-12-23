set -euo pipefail
ulimit -s 262144
mkdir raw
g++ -std=c++17 -O3 run.cpp -o run
G="NS 1 FZ 1 FD .95 TH 1.5 CH .5"
cat >configs.txt <<C
value 8 1024 1 $G
time 8 1024 1 $G TT 2
valuetime 8 1024 1 $G XT .5
race 8 1024 1 $G RC 8
hold 8 1024 1 $G HT 3
hold-shuffle 8 1024 2 $G HT 3
real 8 1024 3 $G
race-real 8 1024 3 $G RC 8
diag-short 8 1024 1 $G FL 3
diag-long 8 1024 1 $G CP 3
diag-order 8 1024 1 $G MX 2
diag-order-short 8 1024 1 $G MX 2 FL 3
value-4x 8 4096 1 $G
hold-4x 8 4096 1 $G HT 3
C
while read -r n c; do for s in $(seq 114000 114127); do echo "$n $s $c"; done; done <configs.txt | xargs -P"$(nproc)" -L1 bash -c 'n=$0; s=$1; ./run "$@" >raw/${n}_$s.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
