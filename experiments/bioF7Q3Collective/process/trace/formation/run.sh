set -eu
b=$(realpath "$1")
export OPENBLAS_NUM_THREADS=1
sh build.sh "$b"
fields=seed,d,arm,k,ctrl,pre,sep,top,switch,verify,own,peer,spill,keep,ok,stay,donor,recipient,cases,hits,AB,BA,AA,k14,k15,k16,k17,k18,k19,identity,fast,slow
python3 ../cochange/run.py "$b" form 82001 4 54 "$fields" "$b/form-out/dev.csv"
if [ "${2:-full}" = dev ];then exit;fi
python3 ../cochange/run.py "$b" form 82101 256 54 "$fields" "$b/form-out/test.csv"
python3 stats_form.py "$b/form-out"
