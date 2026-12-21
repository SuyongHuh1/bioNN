set -euo pipefail
set -C
w=$(mktemp -d)
g++ -std=c++17 -O3 -march=native -I../bioE3 run.cpp -o "$w/run"
root=$PWD
cd "$w"
seq 30000 30255|xargs -P8 -n1 bash -Cec 'timeout 900 ./run "$1" verify >"$1.csv" 2>"$1.err"' _
python3 - "$root" <<'PY'
import sys,csv,filecmp
from pathlib import Path
root=Path(sys.argv[1])/'raw'
for p in sorted(Path('.').glob('*.csv')):
    assert filecmp.cmp(p.with_suffix('.edges'),root/p.with_suffix('.edges'),shallow=False)
    assert not p.with_suffix('.err').stat().st_size
    for a,b in zip(csv.reader(open(p)),csv.reader(open(root/p)),strict=True):
        if a[0]=='R':
            assert a[7]==a[8]
            a[8]=b[8]
        assert a==b
print('Verified all 256 seeds by full simulation')
PY
