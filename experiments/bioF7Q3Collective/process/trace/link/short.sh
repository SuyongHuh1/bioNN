set -eu
python3 short.py
g++ -O3 -std=c++17 -DDIM=48 short.cpp -o short
./short 32401 32500 <../forget/cuts.txt >short.csv
