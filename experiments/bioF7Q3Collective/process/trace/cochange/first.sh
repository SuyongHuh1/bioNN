set -eu
export OPENBLAS_NUM_THREADS=1
b=$1
g++ -std=c++17 -O3 -DDIM=48 -I"$b" first.cpp -o "$b/first"
fields=seed,d,arm,mode,suffix,k,a,dep,ctrl,pre,A,B,old,ma,mb,post,q,err
python3 run.py "$b" first 74001 4 768 "$fields" "$b/results/dev.csv"
python3 run.py "$b" first 74101 256 768 "$fields" "$b/results/test.csv"
python3 first.py "$b/results"
