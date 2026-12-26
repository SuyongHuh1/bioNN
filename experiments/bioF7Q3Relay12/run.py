from pathlib import Path
import subprocess as sp,concurrent.futures as cf
root=Path('../bioF7Q3Relay8')
sp.run(['python3','prepare.py'],cwd=root,check=True)
exec(Path('../bioF7Q3Relay11/run.py').read_text().split('def one(')[0])
h=(root/'model.hpp').read_text()
h=h.replace('struct Net{','''inline int rec=-1;
inline double input12[10][96],v12[10][96],margin12[10][96],inh12[10];
struct Net{''')
a='if(s.v[i]>=TH+s.fa[i]+s.ad[i]+s.S)'
assert h.count(a)==1
h=h.replace(a,'''if(rec>=0&&i>=864&&i<960){
 input12[rec][i-864]=in;v12[rec][i-864]=s.v[i];
 margin12[rec][i-864]=s.v[i]-(TH+s.fa[i]+s.ad[i]+s.S);inh12[rec]=ih;
}'''+a)
Path('meter.hpp').write_text(h)
build('measure',prefix.replace('model.hpp','meter.hpp')+k+Path('tail.inc').read_text())
def job(i):
    r=sp.check_output(['./measure',str(i),'E']+args,text=True)
    Path(f'{i}.txt').write_text(r)
for first in [488000,489000]:
    with cf.ThreadPoolExecutor(8) as pool:list(pool.map(job,range(first,first+16)))
    print(first,flush=True)
