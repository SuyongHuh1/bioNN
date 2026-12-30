#!/bin/bash
# python3와 yowasp-yosys(pip), g++가 있으면 돈다
cd "$(dirname "$0")"; Y=${YOSYS:-yowasp-yosys}
$Y -q -p "read_verilog word.v; hierarchy -top word; proc; write_cxxrtl -header word_sim.cc" || exit 1
I=$($Y-config --datdir 2>/dev/null)/include/backends/cxxrtl/runtime; [ -d "$I" ] || I=$(python3 -c "import yowasp_yosys,os;print(os.path.join(os.path.dirname(yowasp_yosys.__file__),'share/include/backends/cxxrtl/runtime'))")
g++ -O2 -std=c++14 -I"$I" -I. sim.cpp word_sim.cc -o sim && ./sim ${1:-word.log}
$Y -p "read_verilog word.v; synth_intel_alm -family cyclonev -top word; tee -o synth.txt stat" >/dev/null && cat synth.txt
