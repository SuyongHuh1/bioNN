set -eu
cd "$(dirname "$0")"
pids=""
for d in 4 8 12 20; do
 (for f in 8 16 32; do ./replay 2100 24 $d $f > "r${f}_$d.csv"; done) &
 pids="$pids $!"
done
for p in $pids; do wait "$p"; done
for f in 8 16 32; do python report.py $f; done
