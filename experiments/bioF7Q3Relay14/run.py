from pathlib import Path
import subprocess as sp,concurrent.futures as cf
root=Path('../bioF7Q3Relay8')
sp.run(['python3','prepare.py'],cwd=root,check=True)
exec(Path('../bioF7Q3Relay11/run.py').read_text().split('def one(')[0])
h=(root/'model.hpp').read_text().replace('struct Net{','''inline const float* frozen=nullptr;
inline int Pchan=-1,Bchan=-1,gate=3,lag=-1,pulse=-1;
inline float eps=0;
inline vector<float> external;
struct Net{''')
a='if(ext&mem[i])s.v[i]+=TH*ES*(.5f+U(s.g));'
b='for(int i:f){float*w=&s.w[i*N];for(int q=0;q<N;q++)s.buf[((s.t+d[i*N+q])%R)*N+q]+=w[q]*sg;'
assert h.count(a)==h.count(b)==1
h=h.replace(a,'''if(ext&mem[i]){float value=TH*ES*(.5f+U(s.g));s.v[i]+=value;if(frozen)external.push_back(value);}
if(pulse>=0&&i/SZ==pulse)s.v[i]+=eps;''')
h=h.replace(b,'''if(frozen){
   assert(!learn);
   for(int i:f){
     int c=i/SZ;int bit=c==Pchan?1:(c==Bchan?2:0);
     for(int q=0;q<N;q++){
       int extraDelay=0;
       if(bit&&q>=864&&q<960){
         if(!(gate&bit))continue;
         if(lag==bit)extraDelay=3;
       }
       s.buf[((s.t+d[i*N+q]+extraDelay)%R)*N+q]+=frozen[i*N+q]*sg;
     }
     for(int k=0;k<NI;k++)s.bi[(s.t+1)%R*NI+k]+=wi[i*NI+k]*SCI;
   }
  }else '''+b)
Path('meter.hpp').write_text(h)
head=Path('../bioF7Q3Relay12/tail.inc').read_text().split('  cout<<setprecision')[0]
build('study14',prefix.replace('model.hpp','meter.hpp')+k+head+Path('tail.inc').read_text())
def job(i):
    with open(f'{i}.txt','w') as f:sp.run(['./study14',str(i),'E']+args,stdout=f,check=True)
for first in (490000,491000):
    with cf.ThreadPoolExecutor(8) as pool:list(pool.map(job,range(first,first+16)))
    print(first,flush=True)
