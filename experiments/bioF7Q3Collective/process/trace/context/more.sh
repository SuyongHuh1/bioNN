set -eu
python3 more.py
g++ -O3 -std=c++17 -DDIM=48 more.cpp -o more
./more 32101 32200 <../forget/cuts.txt >more.csv
