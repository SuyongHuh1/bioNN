set -euo pipefail
set -C
mkdir dev raw
for n in 512 1024;do
 mkdir "src$n"
 sed "s/N=512/N=$n/" ../bioE3/common.h >"src$n/common.h"
 cp ../bioE3/{net,learner}.h "src$n/"
 g++ -std=c++17 -O3 -march=native -I"src$n" run.cpp -o "run$n"
done
for n in 512 1024;do
 for s in 26000 26001;do ./run"$n" "$s" >dev/"$n-$s.csv";done
done
python3 verify.py
sha256sum plan.md run.cpp launch.sh verify.py ../bioE3/*.h >frozen.sha256
for n in 512 1024;do
 end=27063
 if [[ $n == 512 ]];then end=27255;fi
 seq 27000 "$end"|xargs -P8 -n1 bash -Cec 'timeout 900 ./run"$1" "$2" >raw/"$1-$2.csv" 2>raw/"$1-$2.err"' _ "$n"
done
