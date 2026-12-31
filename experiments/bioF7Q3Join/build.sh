#!/bin/sh
# 저장소 어디서든: sh experiments/bioF7Q3Join/build.sh
cd "$(dirname "$0")" && g++ -O3 -march=native -ffast-math -std=c++17 -shared -fPIC -o libjoin.so join.cpp
cd ../bioF7Q3Change/fix && g++ -O3 -ffp-contract=off -std=c++17 -shared -fPIC -o libfix.so speak2.cpp
