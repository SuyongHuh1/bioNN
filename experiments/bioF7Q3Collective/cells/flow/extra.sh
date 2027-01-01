set -eu
cd "$(dirname "$0")"
python3 - <<'PY'
from pathlib import Path
s=Path('confirm.cpp').read_text().replace('policy==3||policy==7','policy==3||policy==7||policy==8')
s=s.replace('if(policy==7&&old==y)', '''if(policy==8&&old==y){
            const auto &q=m[a*G+g];
            bool clear=q.c[y]>k.theta;
            for(int v=0;v<V;v++)if(v!=y && q.c[v]>k.theta)clear=false;
            if(clear)last[a][g]=0;
        }
        if(policy==7&&old==y)''')
Path('extra.cpp').write_text(s)
s=Path('double.cpp').read_text().replace('"flow.cpp"','"extra.cpp"').replace('mode<=7','mode<=8')
s=s.replace('for(int mode','for(int alt:{0,1})for(int mode').replace('for(int i:{0,1,0,1})m.see(i,0,1);','for(int i:{0,1,0,1}){m.see(i,0,1);if(alt)m.see(i,0,0);}').replace('cout<<mode',"cout<<alt<<' '<<mode")
Path('alt.cpp').write_text(s)
PY
g++ -O3 -std=c++17 alt.cpp -o alt
./alt >alt.txt
g++ -O3 -std=c++17 extra.cpp -o extra
for m in 0 2 7 8;do ./extra "$m" 14501 1000 >"14501-$m.dat" & done
wait
sed 's/range(7)/[0,2,7,8]/' score.py >extra_score.py
python3 extra_score.py 14501 1000 >extra.txt
