set -eu
b=$(realpath "$1")
mkdir -p "$b/ratebuild" "$b/alignment"
export OPENBLAS_NUM_THREADS=1
export CPLUS_INCLUDE_PATH="$PWD/../irregular${CPLUS_INCLUDE_PATH:+:$CPLUS_INCLUDE_PATH}"
sed '/^int main(/,$d' ../irregular/clock.cpp > "$b/ratebuild/schedule.hpp"
sh ../irregular/build.sh "$b" align
. ./batch.sh
sample_set 92001 4 dev
if [ "${2:-}" = dev ];then exit;fi
sample_set 92101 256 test
python3 report_align.py "$b/alignment"
