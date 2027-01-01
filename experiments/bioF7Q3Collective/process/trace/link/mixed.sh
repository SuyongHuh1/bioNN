set -eu
(cd ../split && python3 build.py && python3 follow.py)
(cd ../capacity && python3 build.py)
(cd ../wake && python3 make.py)
(cd ../context && python3 make.py)
(cd ../selfselect && python3 make.py)
python3 make.py
g++ -O3 -std=c++17 -DDIM=48 mixed.cpp -o mixed
./mixed 32401 32500 <../forget/cuts.txt >mixed.csv
