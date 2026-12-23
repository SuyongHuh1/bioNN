set -euo pipefail
mkdir -p raw
g++ -std=c++17 -O3 run.cpp -o run
B="LC 0 SP 0 S0 1 OV 5"; G="$B NE 64 GR 1"; F="$B NE 128 GR 1"; Q="$B NE 64 GR 0 NX 32"; A="MO 1 GA .5 DEL .02"; C="MO 2 GA .3 DEL .02"
cat >configs.txt <<X2
fix-0 $G MO 0 DEL 0
fix-.0001 $G MO 0 DEL .0001
fix-.02 $G MO 0 DEL .02
alone-.3 $G MO 1 GA .3 DEL .02
alone-.5 $G $A
cell-.2 $G MO 2 GA .2 DEL .02
cell-.3 $G $C
wrongcell-.3 $G MO 4 GA .3 DEL .02
alone-nohold $G $A SH 0
cell-nohold $G $C SH 0
alone-equal $Q $A
cell-equal $Q $C
full-fix-0 $F MO 0 DEL 0
full-alone $F $A
full-cell $F $C
few-fix-0 $G CN 96 MO 0 DEL 0
few-alone $G CN 96 $A
few-cell $G CN 96 $C
X2
# 이미 끝난 파일은 건너뛴다. 파일은 다 쓰인 뒤에만 제 이름을 갖는다
while read -r n c; do for s in $(seq 116000 116127); do [ -e "raw/${n}_$s.csv" ] || echo "$n $s $c"; done; done <configs.txt | xargs -r -P"$(nproc)" -L1 bash -c 'n=$0; s=$1; f=raw/${n}_$s; ./run "$@" >$f.tmp && mv $f.tmp $f.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
