set -eu
b=$(realpath "$1")
export OPENBLAS_NUM_THREADS=1
mkdir -p "$b/ratebuild"
sed '/^int main(/,$d' clock.cpp > "$b/ratebuild/schedule.hpp"
export CPLUS_INCLUDE_PATH="$PWD${CPLUS_INCLUDE_PATH:+:$CPLUS_INCLUDE_PATH}"
sh build.sh "$b" bound
run_batch(){
    unset Q3_BOUND_MARGIN
    fields=seed,arm,base,theta,bias,both,err,diff,margin
    python3 ../cochange/run.py "$b" q3bound "$1" "$2" 7 "$fields" "$b/irr/bound-$3.csv"
    fields=seed,d,h,ok,z,J,q6,q8,q10,q12,nBB,mBB,nAA,mAA,nBA,mBA,nAB,mAB
    Q3_BOUND_MARGIN=1 python3 ../cochange/run.py "$b" q3bound "$1" "$2" 6 "$fields" "$b/irr/margin-$3.csv"
}
run_batch 87001 4 dev
if [ "${2:-}" = dev ];then exit;fi
run_batch 87101 256 test
python3 bound_stats.py "$b/irr"
