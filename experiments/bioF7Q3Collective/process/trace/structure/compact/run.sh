set -eu
b=$(realpath "$1")
here=$PWD
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
mkdir -p "$b/compact"
(
 cd ../../redirect
 python3 ../selective/build.py "$b"
 sed '/^int main(/,$d' ../general_exception/compare.cpp > "$b/ge.hpp"
 sed '/^fields=/,$d;s# scope.cpp # "$2/compact.cpp" #;s/q3scope/q3compact/' ../write_scope/run.sh > "$b/build-compact.sh"
 sh "$b/build-compact.sh" "$b" "$here"
)
header=seed,d,mix,env,arm,point,pre,graph,sep,pair,ok,seen,s,e,p,a,b,c,d0,sb,sd,tie,reads,writes,changes,clip,peak,move,flips
python3 ../../cochange/run.py "$b" q3compact 98001 4 1848 "$header" "$b/compact/dev.csv"
if [ "${2:-}" = dev ]; then exit; fi
python3 ../../cochange/run.py "$b" q3compact 98101 256 1848 "$header" "$b/compact/test.csv"
python3 analyze.py "$b/compact" "$b/summary"
