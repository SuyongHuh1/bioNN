set -eu
export OPENBLAS_NUM_THREADS=1
b=$(realpath "$1")
sh build.sh "$b" test
fields=seed,d,arm,reps,i,j,a,k,ctrl,splits,seen,p,graph,post,stable,pre,hit,keep,ok,worst,diag,q,ma,mc,after,err,freshWorst,writes
python3 ../cochange/run.py "$b" test 79001 4 2016 "$fields" "$b/overlap-out/test2-dev.csv"
python3 ../cochange/run.py "$b" test 79101 256 2016 "$fields" "$b/overlap-out/test2.csv"
python3 stats_test.py "$b/overlap-out"
