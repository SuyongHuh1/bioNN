set -eu
export OPENBLAS_NUM_THREADS=1
b=$1
python3 prepare.py "$b"
g++ -std=c++17 -O3 -DDIM=48 -I"$b/gated" -I"$b" branch.cpp -o "$b/branch"
fields=seed,d,arm,task,mode,a,b,dep,ctrl,pre,ready,A,B,old,open,q0,q6,flips,distinct
python3 run.py "$b" branch 75001 4 336 "$fields" "$b/results/branch-dev.csv"
python3 run.py "$b" branch 75101 256 336 "$fields" "$b/results/branch-test.csv"
python3 branch.py "$b/results"
