from pathlib import Path
import subprocess as sp,concurrent.futures as cf
root=Path('../bioF7Q3Relay8')
sp.run(['python3','prepare.py'],cwd=root,check=True)
exec(Path('../bioF7Q3Relay11/run.py').read_text().split('def one(')[0])
h=(root/'model.hpp').read_text().replace('struct Net{','''inline const float *frozen=nullptr,*add15=nullptr;
inline int cut=-1;
inline int band(int d){return (d>8)+(d>17);}
struct Net{''')
a='for(int i:f){float*w=&s.w[i*N];for(int q=0;q<N;q++)s.buf[((s.t+d[i*N+q])%R)*N+q]+=w[q]*sg;'
assert h.count(a)==1
h=h.replace('float in=s.buf[sl*N+i]*inv;', 'float in=s.buf[sl*N+i]*inv;if(add15)in+=add15[i];')
h=h.replace(a,'''if(frozen){
  assert(!learn);
  for(int i:f){
    for(int q=0;q<N;q++){
      int j=i*N+q;
      if(cut>=0&&q>=864&&q<960&&band(d[j])==cut)continue;
      s.buf[((s.t+d[j])%R)*N+q]+=frozen[j]*sg;
    }
    for(int k=0;k<NI;k++)s.bi[(s.t+1)%R*NI+k]+=wi[i*NI+k]*SCI;
  }
 }else '''+a)
Path('meter.hpp').write_text(h)
head=Path('../bioF7Q3Relay12/tail.inc').read_text().split('  cout<<setprecision')[0]
build('study15',prefix.replace('model.hpp','meter.hpp')+k+head+Path('tail.inc').read_text())
def job(i):
    with open(f'{i}.txt','w') as f:sp.run(['./study15',str(i),'E']+args,stdout=f,check=True)
for first in (491000,492000):
    with cf.ThreadPoolExecutor(8) as pool:list(pool.map(job,range(first,first+16)))
    print(first,flush=True)
