set -eu
cd "$(dirname "$0")"
python3 - <<'PY'
from pathlib import Path
s=Path('analog.cpp').read_text()
anchor='            auto charge='
assert s.count(anchor)==1
s=s.replace(anchor,'''            // Active cells discharge competing source and destination lines.
            if(s)for(int v=0;v<4;v++){
                if(v!=old)src[g*4+v].h[d]=0;
                if(v!=y)dest[g*4+v].h[d]=0;
            }
'''+anchor)
Path('reset.cpp').write_text(s)
PY
sed 's/"analog.cpp"/"reset.cpp"/' diagnostic.cpp > probe.cpp
g++ -O3 -std=c++17 probe.cpp -o probe
./probe >probe.txt
g++ -O3 -std=c++17 reset.cpp -o reset
./reset 5 11501 1000 >reset.dat &
./reset 5 12501 1000 >fresh.dat &
./analog 3 12501 1000 >pair.dat &
./reset 8 12501 1000 >digital.dat &
wait
