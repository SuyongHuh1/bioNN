set -eu
export OPENBLAS_NUM_THREADS=1
b=$1
python3 rate-build.py "$b"
sed '/^void evaluate(/,$d' rate.cpp > "$b/ratebuild/learning.hpp"
g++ -std=c++17 -O3 -DDIM=48 -I. -I"$b/ratebuild" -I"$b/gated" -I"$b" audit.cpp -o "$b/audit"
fields=seed,d,high,a,b,inv,base,ctrl,pre,post,hold,resetPre,resetPost,resetHold,calls,error,mismatch,gap,testMiss
python3 run.py "$b" audit 77001 4 48 "$fields" "$b/results/audit-dev.csv"
python3 run.py "$b" audit 77101 256 48 "$fields" "$b/results/audit-test.csv"
python3 audit.py "$b/results"
