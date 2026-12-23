set -euo pipefail
ulimit -s 262144
mkdir raw
g++ -std=c++17 -O3 run.cpp -o run
G="FZ 1 FD .95 TH 1.5 CH 2"
cat >configs.txt <<C
g 8 0 1 NS 4 $G
g-nolink 8 0 1 NS 4 $G LK 0
g-nofatigue 8 0 1 NS 4 $G FZ 0
g-noexcite 8 0 1 NS 4 $G GE 0
g-once 1 0 1 NS 4 $G
g-M64 8 0 1 NS 4 $G M 64
g-M256 8 0 1 NS 4 $G M 256
t-replay 8 1024 1 NS 1 $G
t-shuffle 8 1024 2 NS 1 $G
t-real 8 1024 3 NS 1 $G
t-half 8 1024 1 NS 1 $G CH .5
t-correct 8 1024 5 NS 1 $G CH .5
t-timed 8 1024 1 NS 1 $G CH .5 FX 3
t-both 8 1024 5 NS 1 $G CH .5 FX 3
C
while read -r n c; do for s in $(seq 113000 113127); do echo "$n $s $c"; done; done <configs.txt | xargs -P"$(nproc)" -L1 bash -c 'n=$0; s=$1; ./run "$@" >raw/${n}_$s.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
