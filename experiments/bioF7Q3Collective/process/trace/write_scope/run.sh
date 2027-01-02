set -eu
b=$(realpath "$1")
mkdir -p "$b/ratebuild" "$b/scope"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export CPLUS_INCLUDE_PATH="$PWD/../irregular${CPLUS_INCLUDE_PATH:+:$CPLUS_INCLUDE_PATH}"
sed '/^int main(/,$d' ../irregular/clock.cpp > "$b/ratebuild/schedule.hpp"
sed '/^g++ /,$d' ../irregular/build.sh > "$b/setup.sh"
sh "$b/setup.sh" "$b"
# Only the multiplication in the R update can see the intervention.
python3 - "$b/ratebuild/knockout.hpp" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text()
old='h[g].R[v][d]+=pulse*f[d];'
assert s.count(old)==1
p.write_text(s.replace(old,'h[g].R[v][d]+=pulse*(writeOnly ? writeOnly[d] : f[d]);'))
PY
g++ -std=c++17 -O3 -DDIM=48 -Wall -Wextra -Wno-unused-parameter -I../formation -I../ensemble -I../cochange -I"$b/ratebuild" -I"$b/gated" -I"$b" scope.cpp -o "$b/q3scope"
fields=seed,d,mix,env,boundary,mode,noise,write,read,reps,pre,sep,graph,switch,near,far,links,ok,after,own,peer,spill,keep,changes,columns,l1
batch(){
    python3 ../cochange/run.py "$b" q3scope "$1" "$2" 748 "$fields" "$b/scope/$3.csv"
}
batch 94001 4 dev
if [ "${2:-}" = dev ];then exit;fi
batch 94101 256 test
python3 analyze.py "$b/scope"
