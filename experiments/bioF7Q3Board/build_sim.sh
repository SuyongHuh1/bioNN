#!/bin/bash
# verilator로 core.v를 돌릴 수 있게 만든다
cd "$(dirname "$0")/rtl" && verilator -O3 --cc --exe --build -Wno-fatal -Wno-WIDTH -Wno-DECLFILENAME --top-module core -CFLAGS -O2 -o ../sim core.v sim.cpp 2>&1 | grep -E "Error|error|%Warning-(UNDRIVEN|IMPLICIT|MULTIDRIVEN|LATCH)" ; ls -la sim
