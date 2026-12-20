set -euo pipefail
set -C
mkdir dev raw
for n in 512 1024;do
 mkdir "src$n"
 sed "s/N=512/N=$n/" ../bioE3/common.h >"src$n/common.h"
 cp ../bioE3/{net,learner}.h "src$n/"
 g++ -std=c++17 -O3 -march=native -I"src$n" run.cpp -o "run$n"
done
for s in 25000 25001;do ./run512 "$s" 2 >dev/"$s.csv";done
python3 verify.py
sha256sum plan.md run.cpp launch.sh verify.py ../bioE3/*.h >frozen.sha256
for mode in 512-2 1024-2 512-4;do
 end=26063
 if [[ $mode == 512-2 ]];then end=26255;fi
 seq 26000 "$end"|xargs -P8 -n1 bash -Cec 'timeout 900 ./run"${1%-*}" "$2" "${1#*-}" >raw/"$1-$2.csv" 2>raw/"$1-$2.err"' _ "$mode"
done
