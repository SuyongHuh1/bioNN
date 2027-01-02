 . ./batch.sh
fixed_set(){
 Q3_DIAG=1 python3 ../cochange/run.py "$b" q3fixed "$1" "$2" 8 "$base,pos,neg,phaseA,phaseB,timeA,timeB,blindA,blindB,postA,postB,h1,k,n1,t1,n0,t0" "$b/alignment/disc-$3.csv"
 python3 ../cochange/run.py "$b" q3fixed "$1" "$2" 72 "$fields" "$b/alignment/fix-$3.csv"
}
