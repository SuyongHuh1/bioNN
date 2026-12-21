set -euo pipefail
r=$(mktemp -d ../trace75XXXXXXXX)
mkdir traces
sed '/^ int seed=atoi/a\ ofstream logtrace(argv[2]);' run.cpp >"$r/run.cpp"
sed '/score(both)/r trace.inc' observe.inc >"$r/observe.inc"
g++ -std=c++17 -O3 -march=native -I../bioE3 "$r/run.cpp" -o "$r/run"
export r
seq 39000 39127|xargs -P8 -n1 bash -ec '"$r/run" "$1" traces/"$1.csv" >"$r/$1.csv"; cmp raw/"$1.csv" "$r/$1.csv"' _
echo '128 seed files identical'
