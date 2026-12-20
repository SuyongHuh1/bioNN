set -eu
cd "$(dirname "$0")"
g++ -O3 -std=c++17 bi.cpp -o bi
for m in only repeat rand1 rand4 cycle leak strict local mix;do ./bi "$m" <tasks.in > "$m.raw" & done
wait
python stats.py
