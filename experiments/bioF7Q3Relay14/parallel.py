"""Run after run.py. Compare one complete seed including all probes."""
from pathlib import Path
import subprocess as sp,os
h=Path('meter.hpp').read_text()
a=h.index('   for(int i:f){',h.index('if(frozen){'))
b=h.index('  }else for(int i:f)',a)
h=h[:a]+'''
   // Jobs own disjoint destinations. Within each destination keep sender order.
   if(!f.empty()){
     #pragma omp parallel for schedule(static) num_threads(4)
     for(int job=0;job<18;job++){
       for(int i:f){
         if(job==17){
           for(int k=0;k<NI;k++)s.bi[(s.t+1)%R*NI+k]+=wi[i*NI+k]*SCI;
           continue;
         }
         const int bit=i/SZ==Pchan?1:(i/SZ==Bchan?2:0);
         for(int q=job*64;q<min(N,(job+1)*64);q++){
           const bool path=bit&&q>=864&&q<960;
           if(path&&!(gate&bit))continue;
           const int l=d[i*N+q]+(path&&lag==bit?3:0);
           s.buf[((s.t+l)%R)*N+q]+=frozen[i*N+q]*sg;
         }
       }
     }
   }
'''+h[b:]
Path('parallel.hpp').write_text(h)
Path('parallel.cpp').write_text(Path('study14.cpp').read_text().replace('meter.hpp','parallel.hpp'))
sp.run('g++ -std=c++17 -O3 -march=native -ffast-math -fopenmp parallel.cpp -o omp14'.split(),check=True)
out=Path('omp');out.mkdir(exist_ok=True)
args=Path('../bioF7S3/r10.txt').read_text().split()+' DLY 0 DM 26 AGE .5 SC 8'.split()
with open(out/'491000.txt','w') as f:sp.run(['../omp14','491000','E']+args,stdout=f,check=True,cwd=out,env=dict(os.environ,OMP_DYNAMIC='FALSE',OMP_WAIT_POLICY='PASSIVE'))
for f in ['491000.txt','491000.bin']:
    x=Path(f).read_bytes()
    assert (out/f).read_bytes()==x
    print(f,len(x),'bytes matched')
