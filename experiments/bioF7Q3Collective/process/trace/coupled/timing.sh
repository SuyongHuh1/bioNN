set -eu
b=$(realpath "$1")
export OPENBLAS_NUM_THREADS=1
export CPLUS_INCLUDE_PATH="$PWD/../irregular${CPLUS_INCLUDE_PATH:+:$CPLUS_INCLUDE_PATH}"
mkdir -p "$b/ratebuild" "$b/coupled"
sed '/^int main(/,$d' ../irregular/clock.cpp > "$b/ratebuild/schedule.hpp"
python3 timing.py "$b"
# Independent build from the same headers, preserving their include order.
sed '/^g++ /,$d' ../irregular/build.sh > "$b/prepare.sh"
sh "$b/prepare.sh" "$b"
g++ -std=c++17 -O3 -DDIM=48 -Wall -Wextra -Wno-unused-parameter -I../formation -I../ensemble -I../cochange -I"$b/ratebuild" -I"$b/gated" -I"$b" "$b/timing.cpp" -o "$b/q3timing"
fields=$(sed -n 's/^fields=//p' run.sh)
run_set(){
 python3 ../cochange/run.py "$b" q3timing "$1" "$2" 36 "$fields" "$b/coupled/tm-$3.csv"
}
run_set 91001 4 dev
if [ "${2:-}" = dev ];then exit;fi
run_set 91101 256 test
python3 time_stats.py "$b/coupled"
