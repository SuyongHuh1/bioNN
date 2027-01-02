set -eu
b=$(realpath "$1")
mkdir -p "$b/order"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sed '/^int main(/,$d' ../general_exception/compare.cpp > "$b/ge.hpp"
sed '/^fields=/,$d;s/ scope.cpp / order.cpp /;s/q3scope/q3order/' ../write_scope/run.sh > "$b/build-order.sh"
sh "$b/build-order.sh" "$b"
fields=seed,d,mix,arm,order,cut,pre,sep,ok,pair,seen,a,b,c,d0,acc,margin,ms,me,j,js,je,absj,write,shift,link,pulse,flip,opp,mask,edge,eligible,weight,next,absnext,diffP
batch(){
    python3 batch.py "$b" q3order "$1" "$2" 416 "$fields" "$b/order/$3.csv"
}
batch 96001 4 dev
if [ "${2:-}" = dev ];then exit;fi
batch 96101 256 test
python3 analyze.py "$b/order"
