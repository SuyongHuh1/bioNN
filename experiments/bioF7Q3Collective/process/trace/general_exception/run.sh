set -eu
b=$(realpath "$1")
mkdir -p "$b/ge"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
# Extract exactly the preceding study's single writeOnly intervention and build flags.
sed '/^fields=/,$d;s/ scope.cpp / compare.cpp /;s/q3scope/q3compare/' ../write_scope/run.sh > "$b/build-ge.sh"
sh "$b/build-ge.sh" "$b"
fields=seed,d,mix,layer,arm,point,n,t,eSeen,pSeen,eFirst,pre,sep0,graph,sep,pair,ok,seenOK,a,b,c,d0,allA,allB,allC,allD,other,stable,lost,gain,changed,writes,pAcc
batch(){
    python3 ../cochange/run.py "$b" q3compare "$1" "$2" 1628 "$fields" "$b/ge/$3.csv"
}
batch 95001 4 dev
if [ "${2:-}" = dev ];then exit;fi
batch 95101 256 test
python3 analyze.py "$b/ge"
