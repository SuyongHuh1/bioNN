# usage: sh build.sh BUILD_DIR   (after ../selective/build.py and ../../redirect/run.sh dev)
set -eu
b=$(realpath "$1")
mkdir -p "$b/sc"
sed 's/^int main(/int oldMain(/' ../../redirect/redirect.cpp > "$b/sc/red.hpp"
# expose the fast-axis potentials of the F phase, nothing else changes
sed -e 's/^struct Tap{/inline std::vector<J> warmJ;\nstruct Tap{/' -e 's/calls++;/calls++;warmJ.push_back(current(feature(m,x,z),uniform));/' ../../formation/circuit.hpp > "$b/sc/circuit.hpp"
export CPLUS_INCLUDE_PATH="$PWD/../../irregular"
g++ -std=c++17 -O3 -DDIM=48 -w -I"$b/sc" -I../../formation -I../../ensemble -I../../cochange -I"$b/ratebuild" -I"$b/gated" -I"$b" -I../../redirect -I.. self.cpp -o "$b/q3contact"
