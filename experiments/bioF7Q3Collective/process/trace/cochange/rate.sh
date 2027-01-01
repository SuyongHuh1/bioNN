set -eu
export OPENBLAS_NUM_THREADS=1
b=$1
python3 rate-build.py "$b"
g++ -std=c++17 -O3 -DDIM=48 -I. -I"$b/ratebuild" -I"$b/gated" -I"$b" rate.cpp -o "$b/rate"
fields=seed,d,n,high,mix,mode,a,b,dep,ctrl,pre,A,B,old,open,q6,flip,distinct,midpoint,small,residual
python3 run.py "$b" rate 76001 4 512 "$fields" "$b/results/rate-dev.csv"
python3 run.py "$b" rate 76101 256 512 "$fields" "$b/results/rate-test.csv"
python3 rate.py "$b/results"
