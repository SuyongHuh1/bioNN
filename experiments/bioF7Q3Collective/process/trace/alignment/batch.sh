unset Q3_DIAG
base=seed,d,mix,env,gap
fields=$base,kind,noise,ctrl,pre,sep,graph,switch,ok,after,final,own,peer,spill,keep,near,far,any,links,writes
diag=$base
for f in all z0 z1 z2 weak strong noK h0 h1;do
 diag=$diag,${f}N,${f}Y,${f}R,${f}B
done
diag=$diag,count,pos,hit,high,valid,evidence,confirm,changes
sample_set(){
 Q3_DIAG=1 python3 ../cochange/run.py "$b" q3align "$1" "$2" 44 "$diag" "$b/alignment/time-$3.csv"
 python3 ../cochange/run.py "$b" q3align "$1" "$2" 200 "$fields" "$b/alignment/$3.csv"
}
