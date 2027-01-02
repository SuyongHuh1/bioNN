set -eu
b=$(realpath "$1")
export OPENBLAS_NUM_THREADS=1
sh ../overlap/build.sh "$b" early
fields=seed,d,arm,chain,k,dz,df,small,maxRF,maxBF,maxCurrent,span,Fstates,ties,p,patterns,writeDist,ctrl,pre,top,learn,peer,spill,keep,ok,stable,rangeGap
python3 ../cochange/run.py "$b" early 80001 4 120 "$fields" "$b/ens/dev.csv"
python3 ../cochange/run.py "$b" early 80101 256 120 "$fields" "$b/ens/test.csv"
python3 early_stats.py "$b/ens"
