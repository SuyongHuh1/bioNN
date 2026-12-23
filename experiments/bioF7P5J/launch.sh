set -euo pipefail
ulimit -s 262144
mkdir raw
g++ -std=c++17 -O3 run.cpp -o run
g++ -std=c++17 -O3 old.cpp -o old
F="LC 0 SP 0 S0 1"
L="NE 64 OV 5 MS 16"
I="NE 64 OV 5 IM 8 NX 4 RP 32"
O="NS 4 FZ 1 FD .95 TH 1.5 CH .5"
cat >configs.txt <<C
old-16 old 8 0 1 $O
old-1024 old 512 0 1 $O
new-16 run $F DEL 0 NE 4
load-0 run $F DEL 0 $L
load-.00125 run $F DEL .00125 $L
load-.0025 run $F DEL .0025 $L
load-.005 run $F DEL .005 $L
load-.01 run $F DEL .01 $L
load-.02 run $F DEL .02 $L
load-spectrum run LC 0 SP 2 SMIN .015625 DEL .02 $L
load-two run LC 0 SP 1 SMIN .015625 DEL .02 $L
load-coupled run LC 1 SP 2 SMIN .015625 DEL .02 $L
load-M256 run $F DEL 0 $L M 256
load-M1024 run $F DEL 0 $L M 1024
full-0 run $F DEL 0 NE 128 OV 5
full-.00125 run $F DEL .00125 NE 128 OV 5
often-0 run $F DEL 0 $I
often-.00125 run $F DEL .00125 $I
often-coupled run LC 1 SP 2 SMIN .015625 DEL .02 $I
bad-0 run $F DEL 0 NE 16 OV 5
bad-.34 run $F DEL 0 NE 16 OV 5 BAD .34
C
while read -r n b c; do for s in $(seq 115000 115127); do echo "$n $b $s $c"; done; done <configs.txt | xargs -P"$(nproc)" -L1 bash -c 'n=$0; b=$1; s=$2; shift; ./$b "$@" >raw/${n}_$s.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
