set -eu
cd "$(dirname "$0")"
for f in bl follow;do g++ -O3 -std=c++17 "$f.cpp" -o "$f"; "./$f";done
python report.py >results.txt
python extra.py >extra.txt
