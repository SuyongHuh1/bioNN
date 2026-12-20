set -eu
cd "$(dirname "$0")"
g++ -std=c++17 -O3 -march=native race.cpp -o race
./race 0
./race 1
python wave.py
g++ -std=c++17 -O3 -march=native wave.cpp -o wave
./wave 1
python report.py > report.txt
