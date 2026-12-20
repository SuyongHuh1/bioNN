set -eu
cd "$(dirname "$0")"
python delay.py
g++ -O3 -std=c++17 delay.cpp -o delay
for i in {0..7}; do ./delay $i & done
wait
python late_report.py
