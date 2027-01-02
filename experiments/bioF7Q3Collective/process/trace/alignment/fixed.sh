set -eu
b=$(realpath "$1")
mkdir -p "$b/ratebuild" "$b/alignment"
export OPENBLAS_NUM_THREADS=1
export CPLUS_INCLUDE_PATH="$PWD/../irregular${CPLUS_INCLUDE_PATH:+:$CPLUS_INCLUDE_PATH}"
sed '/^int main(/,$d' ../irregular/clock.cpp > "$b/ratebuild/schedule.hpp"
sed '/^g++ /,$d' ../irregular/build.sh > "$b/setup.sh"
sh "$b/setup.sh" "$b"
python3 fixed.py "$b"
g++ -std=c++17 -O3 -DDIM=48 -Wall -Wextra -Wno-unused-parameter -I. -I../formation -I../ensemble -I../cochange -I"$b/ratebuild" -I"$b/gated" -I"$b" "$b/ratebuild/fixed.cpp" -o "$b/q3fixed"
. ./fixed_batch.sh
fixed_set 93001 4 dev
if [ "${2:-}" = dev ];then exit;fi
fixed_set 93101 256 test
python3 fixed_stats.py "$b/alignment"
