set -eu
b=$(realpath "$1")
export OPENBLAS_NUM_THREADS=1
mkdir -p "$b/ratebuild"
sed '/^int main(/,$d' form.cpp > "$b/ratebuild/testtools.hpp"
# testtools.hpp imports circuit.hpp from the current study.
export CPLUS_INCLUDE_PATH="$PWD${CPLUS_INCLUDE_PATH:+:$CPLUS_INCLUDE_PATH}"
sh build.sh "$b" audit
fields=seed,d,mix,ctrl,pre,sep,graph,switch,hyp,ok,collision,k24,reset,balanced,repeat,stable,before,donor,perfect,fitted,err
python3 ../cochange/run.py "$b" audit 83001 4 10 "$fields" "$b/form-out/audit-dev.csv"
if [ "${2:-full}" = dev ];then exit;fi
python3 ../cochange/run.py "$b" audit 83101 256 10 "$fields" "$b/form-out/audit-test.csv"
python3 stats_audit.py "$b/form-out"
