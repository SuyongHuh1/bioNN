set -eu
b=$(realpath "$1")
export OPENBLAS_NUM_THREADS=1
export CPLUS_INCLUDE_PATH="$PWD/../irregular${CPLUS_INCLUDE_PATH:+:$CPLUS_INCLUDE_PATH}"
mkdir -p "$b/ratebuild" "$b/coupled"
sed '/^int main(/,$d' ../irregular/clock.cpp > "$b/ratebuild/schedule.hpp"
sh ../irregular/build.sh "$b" couple
fields=seed,d,mix,env,kind,given,noise,ctrl,pre,sep,graph,switch,ok,after,final,own,peer,spill,keep,near,far,any,links,passes,tries,updates,absWrite
run_set(){
 python3 ../cochange/run.py "$b" q3couple "$1" "$2" 203 "$fields" "$b/coupled/$3.csv"
}
run_set 88001 4 dev
if [ "${2:-}" = dev ];then exit;fi
run_set 88101 256 test
python3 report.py "$b/coupled"
