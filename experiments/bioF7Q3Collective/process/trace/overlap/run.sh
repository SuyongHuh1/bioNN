set -eu
export OPENBLAS_NUM_THREADS=1
b=$(realpath "$1")
sh build.sh "$b" overlap
fields=seed,d,arm,chain,i,j,a,k,ctrl,z,p,patterns,pre,graph,post,stable,hit,keep,goal,ok,diag,q,ma,mc,after,err
python3 ../cochange/run.py "$b" overlap 78001 4 2016 "$fields" "$b/overlap-out/dev.csv"
python3 ../cochange/run.py "$b" overlap 78101 256 2016 "$fields" "$b/overlap-out/test.csv"
python3 stats_overlap.py "$b/overlap-out"
