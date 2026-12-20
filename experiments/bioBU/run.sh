set -eu
cd "$(dirname "$0")"
python extra.py
for name in bu stream extra;do
g++ -std=c++17 -O3 $name.cpp -o $name
for i in {0..7};do ./$name $i & done
wait
done
python report.py
