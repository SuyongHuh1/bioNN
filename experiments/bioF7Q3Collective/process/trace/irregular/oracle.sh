set -eu
b=$(realpath "$1")
export OPENBLAS_NUM_THREADS=1
mkdir -p "$b/ratebuild"
sed '/^int main(/,$d' clock.cpp > "$b/ratebuild/schedule.hpp"
export CPLUS_INCLUDE_PATH="$PWD${CPLUS_INCLUDE_PATH:+:$CPLUS_INCLUDE_PATH}"
sh build.sh "$b" oracle
fields=seed,arm,ctrl,graph,pre,op,weak,indirect,fgraph,fpre,fop,fw,fi,n1,s1,n2,s2,n3,s3,n4,s4
python3 ../cochange/run.py "$b" q3oracle 86001 4 7 "$fields" "$b/irr/or-dev.csv"
if [ "${2:-}" = dev ];then exit;fi
python3 ../cochange/run.py "$b" q3oracle 86101 256 7 "$fields" "$b/irr/or-test.csv"
python3 oracle_stats.py "$b/irr"
