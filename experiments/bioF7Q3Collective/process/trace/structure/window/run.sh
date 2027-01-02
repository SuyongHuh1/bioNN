set -eu
b=$(realpath "$1")
here=$PWD
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
mkdir -p "$b/window"
if [ "${2:-}" != test ]; then
(
 cd ../../redirect
 python3 ../selective/build.py "$b"
 # Only expose F's input tap and a read-only first probe to the harness.
 sed '/^int main(/,$d;s#../alignment/stream.hpp#windowstream.hpp#' ../general_exception/compare.cpp > "$b/ge.hpp"
 sed -e '/^struct Physical{/a\    array<float,FN> fast{};Inputs firstIn{};' \
     -e '/tap0.sample(m,a.x,a.z);/i\            fast[i]=current(feature(m,a.x,a.z),true)[0];' \
     -e '/clear=m.h\[g\];ctrl=common(m,t);/a\        {auto check=m;bool good=true;firstIn=at(check,t,mix,carry,env.gaps[FN],good);}' \
     ../alignment/stream.hpp > "$b/windowstream.hpp"
 sed '/^fields=/,$d;s# scope.cpp # -I../alignment "$2/window.cpp" #;s/q3scope/q3window/' ../write_scope/run.sh > "$b/build-window.sh"
 sh "$b/build-window.sh" "$b" "$here"
)
fi
header=seed,d,mix,env,route,rule,arm,point,pre,graph,sep,pair,ok,seen,s,e,p,a,b,c,d0,sb,sd,tie,reads,writes,changes,clip,peak,move,flips,sep0,sepF,emptyF,drift,eligible,kept,inner,longer,adds,absent,two,far
if [ "${2:-}" != test ]; then
 python3 ../../cochange/run.py "$b" q3window 99001 4 8064 "$header" "$b/window/dev.csv"
fi
if [ "${2:-}" = dev ]; then exit; fi
python3 ../../cochange/run.py "$b" q3window 99101 256 8064 "$header" "$b/window/test.csv"
python3 analyze.py "$b/window" "$b/summary"
