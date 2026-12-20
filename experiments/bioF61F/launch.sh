set -eu
./run
(cd dev; for i in 20800 20801; do timeout 600 ../run $i >$i.csv; done)
python3 verify.py
sha256sum plan.md run.cpp ../bioE3/*.h ../bioE3/main.cpp >frozen.sha256
cd confirm
seq 23000 23031 |xargs -P8 -n1 sh -c 'timeout 600 ../run "$1" >"$1.csv" 2>"$1.err"' _
