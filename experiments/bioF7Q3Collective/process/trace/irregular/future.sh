set -eu
b=$(realpath "$1")
export OPENBLAS_NUM_THREADS=1
sh build.sh "$b" future
fields=seed,d,mix,law,reps,sep0,op0,start,anySep,anyOp,first,all,last,tail,tailSep,late,lateSep,correctN,match,checks,elapsed,sq
python3 ../cochange/run.py "$b" q3future 84001 4 144 "$fields" "$b/irr/dev.csv"
if [ "${2:-}" = dev ]; then exit; fi
python3 ../cochange/run.py "$b" q3future 84101 256 144 "$fields" "$b/irr/test.csv"
python3 future_stats.py "$b/irr"
