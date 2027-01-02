"""Observer only; use the same build directory and input stream as run.sh."""
import sys
import subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
here=Path(__file__).resolve().parent
b=Path(sys.argv[1]).resolve()
src=(here/'window.cpp').read_text().split('int main(')[0]
instrument=r"""
long long crossTab[2][2]{};
struct Track {
    long long count=0,possible=0,moved=0,different=0,disagree=0,stuck=0;
    void print(){
        for(auto n:{count,possible,moved,different,disagree,stuck})cout<<n<<" ";
    }
} tapF,tapG;
void auditPhysical(const Physical&d){
    Sensor span{Span},leak{Leak};
    auto step=[&](float val,Track&log){
        J j={val,0},old=leak.u;
        log.count++;
        log.disagree+=leak.read(j)!=span.read(j);
        span.observe(j);leak.observe(j);
        log.different+=span.u!=leak.u;
        if(old[0]<=old[1]){
            log.possible+=(val>old[0])+(val<old[1]);
            log.moved+=(leak.u[0]>old[0])+(leak.u[1]<old[1]);
        }
    };
    long long n=tapF.moved,p=tapF.possible;
    for(float val:d.fast)step(val,tapF);
    tapF.stuck+=n==tapF.moved&&p<tapF.possible;
    n=tapG.moved;p=tapG.possible;
    for(auto&v:d.past)step(v.j[0],tapG);
    tapG.stuck+=n==tapG.moved&&p<tapG.possible;
}
"""
def change(before,after):
    global src
    assert src.count(before)==1
    src=src.replace(before,after)
change('struct PastSet {',instrument+'\nstruct PastSet {')
change('Physical d(run,t,mix,env.env);','''Physical d(run,t,mix,env.env);
    auditPhysical(d);
    if(t.L!=0||mix!=audit::noBB||string(layer.name)!="both")return;''')
change('routeID:{Mean,Span,Leak}','routeID:{Span}')
change('ruleID:{Tag,Gate,Nest,Raw}','ruleID:{Nest}')
change('sep+=a;pair+=b;ok+=c;seen+=d;', '''sep+=a;pair+=b;ok+=c;seen+=d;
        if(len==7&&mode==Q8)crossTab[x.graph&&y.graph][c]++;''')
change('for(int a=0;a<Count;a++)for(int pt=0;pt<7;pt++){','return;for(int a=0;a<Count;a++)for(int pt=0;pt<7;pt++){')
src+=r"""
int main(int argc,char**argv){
    using namespace windowlab;
    setup();arm='L';mixedLeak=true;
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1}){
        Task t(s,d);auto init=t;init.out[1]=t.out[0];auto base=initial(init);
        for(auto mix:{audit::noBB,audit::noAA,audit::noBA,audit::noAB})
            for(int l:{4,0,6})windowlab::experiment(t,mix,ge::layers[l],base);
    }
    tapF.print();tapG.print();
    for(auto&row:crossTab)for(auto k:row)cout<<k<<" ";
    cout<<endl;
}
"""
(b/'diagnosis.cpp').write_text(src)
trace=here.parent.parent
cmd=['g++','-std=c++17','-O3','-DDIM=48']
for inc in ('alignment','formation','ensemble','cochange','irregular'):
    cmd+=['-I',trace/inc]
for sub in ['ratebuild','gated','']:
    cmd+=['-I',b/sub]
subprocess.run(cmd+[b/'diagnosis.cpp','-o',b/'diagnosis'],check=True)
def block(s):
    with (trace/'forget/cuts.txt').open() as f:
        out=subprocess.check_output([b/'diagnosis',str(s),str(s+4)],stdin=f)
    v=np.fromstring(out,sep=' ',dtype=np.int64)
    assert len(v)==16
    return v
with ThreadPoolExecutor(8) as pool:
    r=np.sum(list(pool.map(block,range(99101,99357,4))),axis=0)
assert r[0]==256*24*1920 and r[6]==256*24*1635
print('stage visits possible_inward actual_inward distinct_ranges differing_codes stuck_histories')
print('F',*r[:6]);print('G_past',*r[6:12])
assert sum(r[12:])==3072
row=pd.read_csv(b/'summary/primary.csv').query("route=='span' and rule=='nest' and arm=='q8' and point=='e6'").iloc[0]
assert r[13]+r[15]==round(3072*row.ok)
assert r[14]+r[15]==round(3072*row.graph)
print('main e6, graph incorrect or correct by fail or success')
print('incorrect',*r[12:14]);print('correct',*r[14:16])
