set -eu
cd "$(dirname "$0")"
(cd ../.. && python3 build.py)
(cd .. && grep '^sed ' latch.sh | head -1 | bash)
python3 generate.py
g++ -std=c++17 -O3 test.cpp -o test
for i in 0 1 2;do ./test "$i" > "$i.dat";done
python3 analysis.py
