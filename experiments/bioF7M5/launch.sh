set -euo pipefail
ulimit -s 32768
mkdir raw
python3 build.py
g++ -std=c++17 -O3 run.cpp -o run
for phase in 0 '1 2 3'; do
 for s in {93000..93031}; do for a in $phase; do echo "$s $a"; done; done | xargs -P8 -n2 bash -c './run "$0" "$1" >raw/$0-$1.csv 2>raw/$0-$1.cpu || exit 255'
 if [[ $phase == 0 ]]; then
  awk -F, '$4=="X"' ../bioF7M4/raw/*.csv >ref.csv
  sed 's/,00,/,X,/' raw/*-0.csv | awk -F, '$5!=8192' | cmp - ref.csv
 fi
done
awk '{t[$1]+=$3} END{for(s in t)if(t[s]>=3000)exit 1}' raw/*.cpu
sha256sum raw/*.csv >hashes.txt
