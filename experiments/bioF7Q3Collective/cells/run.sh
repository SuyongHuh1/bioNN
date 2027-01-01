#!/bin/bash
set -eu
cd "$(dirname "$0")"
(cd .. && python3 build.py)
sed '/^int main/,$d; /#include/d' ../local.cpp >common.hpp
g++ -std=c++17 -O3 cell.cpp -o cell
bash dev.sh
./cell 5001 1000 1 5 -1 .18 >base.dat
./cell 5001 1000 1 5 .25 .30 >new.dat
./cell 5001 1000 0 1 .25 .30 >flat.dat
python3 analysis.py
