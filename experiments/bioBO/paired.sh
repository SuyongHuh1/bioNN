set -eu
cd "$(dirname "$0")"
sed -e 's/4400/4500/g;s/4480/4580/g;s/"r"+tag/"p"+tag/;s/"t"+tag/"discard"+tag/;s/if(D<8)continue;/continue;/' main.cpp > paired.cpp
g++ -O3 -std=c++17 paired.cpp -o paired
for d in 1 4 8 12 20; do ./paired $d & done
wait
python paired.py
