#!/bin/bash
# 회로를 정수로 바꾼 libfixed.so를 만든다
cd "$(dirname "$0")"; python3 ../bioF7Q3Audit/audit.py small 1 1 >/dev/null; cp ../bioF7Q3Ties/audit.cpp . && python3 patch_fixed.py && g++ -O3 -ffp-contract=off -std=c++17 -shared -fPIC -o libfixed.so fixed.cpp
