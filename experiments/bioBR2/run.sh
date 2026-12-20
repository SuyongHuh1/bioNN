set -eu
cd "$(dirname "$0")"
for name in a bc extra cap;do
g++ -std=c++17 -O3 $name.cpp -o $name
for i in {0..7};do ./$name $i & done
wait
done
python report.py
