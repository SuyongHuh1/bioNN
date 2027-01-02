set -eu
b=$(realpath "$1")
export OPENBLAS_NUM_THREADS=1
sh ../overlap/build.sh "$b" width
fields=seed,d,arm,chain,own,r,k,ctrl,p,pre,top,learn,peer,spill,keep,center,ok,active,other,tested,stable,weakest,err
python3 ../cochange/run.py "$b" width 81001 4 280 "$fields" "$b/ens/width-dev.csv"
python3 ../cochange/run.py "$b" width 81101 256 280 "$fields" "$b/ens/width-test.csv"
python3 width_stats.py "$b/ens"
