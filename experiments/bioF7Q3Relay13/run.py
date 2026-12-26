from pathlib import Path
import subprocess as sp,concurrent.futures as cf
root=Path('../bioF7Q3Relay8')
sp.run(['python3','prepare.py'],cwd=root,check=True)
exec(Path('../bioF7Q3Relay11/run.py').read_text().split('def one(')[0])
h=(root/'model.hpp').read_text().replace('struct Net{','''using Raster=array<vector<int>,5>;
inline const vector<int>* events=nullptr;
inline int b0=-1;
inline const float* prior=nullptr;
struct Net{''')
a='for(int i:f){float*w=&s.w[i*N];for(int q=0;q<N;q++)s.buf[((s.t+d[i*N+q])%R)*N+q]+=w[q]*sg;'
assert h.count(a)==1
h=h.replace(a,'''if(events){
  assert(!learn);
  auto send=[&](int i){
    const float*w=prior&&i>=b0&&i<b0+48?prior+i*N:&s.w[i*N];
    for(int q=864;q<960;q++)s.buf[((s.t+d[i*N+q])%R)*N+q]+=w[q]*sg;
  };
  for(int i:f)if(i<b0)send(i);
  for(int i:*events)send(i);
  for(int i:f)if(i>=b0+48)send(i);
  for(int i:f){
    for(int q=0;q<N;q++)if(q<864||q>=960)s.buf[((s.t+d[i*N+q])%R)*N+q]+=s.w[i*N+q]*sg;
    for(int k=0;k<NI;k++)s.bi[(s.t+1)%R*NI+k]+=wi[i*NI+k]*SCI;
  }
 }else '''+a)
Path('replay.hpp').write_text(h)
head=Path('../bioF7Q3Relay12/tail.inc').read_text().split('  cout<<setprecision')[0]
build('study13',prefix.replace('model.hpp','replay.hpp')+k+head+Path('tail.inc').read_text())
def job(i):
    p=sp.check_output(['./study13',str(i),'E']+args,text=True)
    Path(f'{i}.txt').write_text(p)
for first in (489000,490000):
    with cf.ThreadPoolExecutor(8) as pool:list(pool.map(job,range(first,first+16)))
    print(first,flush=True)
