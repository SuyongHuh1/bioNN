"""Build a mixed-length version of Through. Keep raw files out of the checkout."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import argparse, subprocess as sp, sys, tempfile

here=Path(__file__).resolve().parent
arms='LRVKASTU'
stages={'dev':(1841901,8),'test':(1842101,256)}
cols={
 'pair':'arm,seed,task,d,common,old,f,g,revF,revG,swapF,eraseF,swapG,keep,one,joint,strict,clearHits,cutOrder,cutCommon,pulse,norm,df,dg,peak,worst,used,calls,bad',
 'tri':'arm,seed,omit,special,position,polarity,common,old,fBranch,gBranch,f,g,joint,legacyResidual,peak,worst,used,calls,bad'}
def check(path,h):
    assert sha256(path.read_bytes()).hexdigest()==h,path
    return path.read_text()
def change(s,a,b):
    assert s.count(a)==1,(a,s.count(a))
    return s.replace(a,b)
def build(b,headers):
    if headers is None:
        sp.run([sys.executable,here.parent/'local/build.py',b],check=True)
        headers=b
    h=check(headers/'contacts_model.hpp','6a476646c81e5d9a72cef2c6d4bfcbf5cf372b6a4ad1849410a302ab3399841c')
    t=check(headers/'task.hpp','c1bb1132a1a613e10c5a94fd8800b69b98db74b85798cd42ae8f24859c495523')
    s=check(here.parent/'through/through.cpp','296cdfc9632295d0ca8cd714f066afc1eb32838ac97f9678ab314c5ace18e9c8')
    h=change(h,'struct Model{','#include "cell.hpp"\nstruct Model{')
    h=change(h,'            z[d]=dead[d]?0:.5f*z[d]+u;\n','')
    marker='        for(int v=0;v<4;v++)x[v]+=inner_product(f.begin()'
    h=change(h,marker,'        advanceState(z,base.u.data()+a*DIM,strength);\n'+marker)
    marker='        int out=max_element(x.begin(),x.end())-x.begin();'
    h=change(h,marker,'        for(float v:x)if(!isfinite(v))throw NonFinite{};\n'+marker)
    (b/'contacts_model.hpp').write_text(h)
    (b/'task.hpp').write_text(t)
    f=t[t.index('Run initial('):t.index('// Normalized 10-second')]
    f=change(f,'Run initial(const Task&t){',r'''Run trainMixed(const vector<Task>& train){
 const Task&t=train.at(0); mt19937 schedule(t.seed+39041);''')
    f=change(f,'   for(int i:order){\n     auto p=pass(r.m,t,i,true);',r'''   array<int,16> index{};
   for(int j=0;j<16;j++)index[j]=j%4;
   shuffle(index.begin(),index.end(),schedule);
   int count[2]={};
   for(int i:order){
     const auto &u=train.at(index.at(count[i]++));
     auto p=pass(r.m,u,i,true);''')
    src=s[s.index('char arm='):s.index('struct Trial{')]+f+s[s.index('using Words='):s.index('int main(')]
    src=change(src,'void monitor(const Vec&){}','void monitor(const Vec&f){audit.feature(f);}')
    src=change(src,"cerr<<seed<<','<<omit","cout<<\"tri,\"<<design<<','<<seed<<','<<omit")
    src=change(src,r"<<err<<'\n';",r"<<err;audit.emit(cout);")
    (b/'main.cpp').write_text(src+'\n#include "modes.cpp"\n')
    sp.run(['g++','-std=c++17','-O3','-DDIM=48','-Wall','-Wextra','-Wno-unused-parameter',
            '-I',b,'-I',here,b/'main.cpp','-o',b/'run'],check=True)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('stage',choices=stages)
    parser.add_argument('output',type=Path)
    parser.add_argument('--jobs',type=int,default=4)
    parser.add_argument('--headers',type=Path)
    a=parser.parse_args()
    dest=a.output.resolve()
    assert here.parents[4] not in (dest,*dest.parents)
    dest.mkdir(exist_ok=True,parents=True)
    start,n=stages[a.stage]
    cuts=check(here.parent/'forget/cuts.txt','4c0d6fc83e871d0976c77f41f1dda532d8287516d70a2cfd253df00be3f39518')
    with tempfile.TemporaryDirectory() as tmp:
        b=Path(tmp)
        build(b,a.headers)
        def worker(job):
            i,arm=job
            r=sp.run([b/'run',str(i),str(i+4),arm],input=cuts,capture_output=True,text=True)
            assert r.returncode==0 and not r.stderr,(job,r.stderr[-500:])
            part={k:[] for k in cols}
            for line in r.stdout.splitlines(keepends=True):
                k,s=line.split(',',1)
                assert s.startswith(arm+',') and s.count(',')==cols[k].count(','),line
                part[k].append(s)
            assert len(part['pair'])==396 and len(part['tri'])==96
            return part
        with ThreadPoolExecutor(max_workers=a.jobs) as pool:
            results=list(pool.map(worker,[(i,arm) for i in range(start,start+n,4) for arm in arms]))
        for k in cols:
            out=dest/(a.stage+'-'+k+'.csv')
            data=(cols[k]+'\n'+''.join(''.join(x[k]) for x in results)).encode()
            out.write_bytes(data)
            print(out.name,len(data.splitlines())-1,sha256(data).hexdigest())
if __name__=='__main__':
    main()
