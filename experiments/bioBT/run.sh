set -eu
cd "$(dirname "$0")"
python follow.py
for name in bt follow; do
g++ -O3 -std=c++17 $name.cpp -o $name
for i in {0..7};do ./$name $i & done
wait
done
python report.py
