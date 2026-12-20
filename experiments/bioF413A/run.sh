set -eu
for name in learn readout; do
g++ -std=c++17 -O3 -march=native "$name.cpp" -o "$name"
for i in {0..7}; do ./"$name" "$i" & done
wait
done
python analysis.py > results.txt
