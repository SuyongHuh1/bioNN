set -eu
b=$(realpath "$1")
export OPENBLAS_NUM_THREADS=1
sh build.sh "$b" clock
fields=seed,d,mix,arm,ctrl,pre,sep,graph,switch,ok,after,final,canon,own,peer,spill,keep,direct,other,events
python3 ../cochange/run.py "$b" q3clock 85001 4 168 "$fields" "$b/irr/time-dev.csv"
if [ "${2:-}" = dev ]; then exit; fi
python3 ../cochange/run.py "$b" q3clock 85101 256 168 "$fields" "$b/irr/time-test.csv"
python3 clock_stats.py "$b/irr"
