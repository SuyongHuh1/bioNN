#!/bin/sh
cd "$(dirname "$0")" && sh ../bioF7Q3Join/build.sh && g++ -O3 -march=native -ffast-math -std=c++17 -shared -fPIC -o libfinal.so final.cpp
