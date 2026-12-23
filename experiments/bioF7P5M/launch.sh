set -euo pipefail
mkdir -p raw
g++ -std=c++17 -O3 run.cpp -o run
V="NE 32 OV 4"
cat >configs.txt <<X2
many-two B 1 MB 512 YB .1
many-one1024 B 0 MA 1024
v0-one B 0 $V
v1-two B 1 MB 512 YB .1 $V VA 1
v1-twolink B 1 MB 512 YB .1 BB 1 $V VA 1
v1-gain3 B 0 IG 3 $V VA 1
v1-one1024 B 0 MA 1024 $V VA 1
v2-two B 1 MB 512 YB .1 $V VA 2
v2-gain3 B 0 IG 3 $V VA 2
v2-one1024 B 0 MA 1024 $V VA 2
X2
# 이미 끝난 파일은 건너뛴다. 파일은 다 쓰인 뒤에만 제 이름을 갖는다
while read -r n c; do for s in $(seq 118000 118127); do [ -e "raw/${n}_$s.csv" ] || echo "$n $s $c"; done; done <configs.txt | xargs -r -P"$(nproc)" -L1 bash -c 'n=$0; s=$1; f=raw/${n}_$s; ./run "$@" >$f.tmp && mv $f.tmp $f.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
