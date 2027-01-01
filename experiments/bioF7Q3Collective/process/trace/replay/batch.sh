set -eu
pids=""
for j in 0 1 2 3 4;do
 a=$(($2+100*j))
 ./run "$1" "$a" $((a+99)) < ../forget/cuts.txt > "$1.$j" &
 pids="$pids $!"
done
for p in $pids;do wait "$p";done
cat "$1".[0-4] > "$1.csv"
