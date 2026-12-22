set -euo pipefail
ulimit -s 262144
mkdir raw
g++ -std=c++17 -O3 run.cpp -o run
# 규칙 굳는시간 빈시간 쓰임기준 위치섞기 단계수
{ echo "0 512 0 10 0 5"; for r in 1 5 9 13; do for g in 0 2048; do echo "$r 512 $g 10 0 4"; done; done; echo "13 512 2048 10 1 4"; echo "1 64 0 10 0 4"; for t in 128 2048; do for g in 0 2048; do echo "13 $t $g 10 0 4"; done; done; } >configs.txt
while read -r c; do for s in $(seq 112000 112127); do echo "$s $c"; done; done <configs.txt | xargs -P"$(nproc)" -L1 bash -c './run "$0" 1 0 0 0 "$@" >raw/$1-$2-$3-$5_$0.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
