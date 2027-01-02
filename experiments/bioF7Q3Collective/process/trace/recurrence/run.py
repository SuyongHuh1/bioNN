"""Derive from Through. The design switch is independent of the learning arm."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from hashlib import sha256
import argparse, subprocess as sp, sys, tempfile

here=Path(__file__).resolve().parent
def checked(path, digest):
    assert sha256(path.read_bytes()).hexdigest()==digest, path
    return path.read_text()
def change(text,a,b):
    assert text.count(a)==1,a
    return text.replace(a,b)

def build(b,headers):
    if headers is None:
        sp.run([sys.executable,here.parent/'local/build.py',b],check=True)
        headers=b
    h=checked(headers/'contacts_model.hpp','6a476646c81e5d9a72cef2c6d4bfcbf5cf372b6a4ad1849410a302ab3399841c')
    t=checked(headers/'task.hpp','c1bb1132a1a613e10c5a94fd8800b69b98db74b85798cd42ae8f24859c495523')
    (b/'task.hpp').write_text(t)
    h=change(h,'struct Model{','#include "circuit.hpp"\nstruct Model{')
    h=change(h,'            z[d]=dead[d]?0:.5f*z[d]+u;\n','')
    # readX must still see the old state. Move the entire simultaneous write after that loop.
    marker='        for(int v=0;v<4;v++)x[v]+=inner_product(f.begin()'
    h=change(h,marker,'        advance(z,Vec(z),dead,base.u.data()+a*DIM,strength);\n'+marker)
    marker='        int out=max_element(x.begin(),x.end())-x.begin();'
    h=change(h,marker,'        for(float s:x)audit.bad|=!isfinite(s);\n'+marker)
    # Fail at the first nonfinite score, before copying or comparing NaN-valued heads.
    h=change(h,marker,'        if(audit.bad)throw NonFinite{};\n'+marker)
    (b/'contacts_model.hpp').write_text(h)
    src=checked(here.parent/'through/through.cpp','296cdfc9632295d0ca8cd714f066afc1eb32838ac97f9678ab314c5ace18e9c8')
    s=src[src.index("char arm="):]
    s=change(s,'void monitor(const Vec&){}','void monitor(const Vec&f){audit.feature(f);}')
    s=change(s,'struct Trial{','#include "checks.hpp"\nstruct Trial{')
    s=change(s,'auto &u=a.base.u;\n    double k=ldexp(3./8,-d-(strong?2:0));','DV theory=predicted(a,t,d,strong);')
    s=change(s,'double exp=k*(u[DIM*t.sym[2]+j]-u[DIM*t.sym[1]+j]);','double exp=theory[j];')
    s=change(s,'Trial r;','audit={}; Trial r;TimeTest tt;')
    s=change(s,'bool got=test(normal','if(!strong)tt.eval(base.m,opposite.m,normal,t,d,side,y0,y1);\n        bool got=test(normal')
    s=change(s,"cout<<arm<<','<<key","tt.emit(seed,d,strong);\n    cout<<\"pair,\"<<design<<','<<key")
    s=change(s,r"cout<<'\n';",r"""
    if(design=='R'&&d==8)cout<<','<<tt.cutOK<<','<<tt.cutF<<','<<tt.cutG<<','<<tt.back;
    else cout<<",-1,-1,-1,-1";
    auditColumns(cout);cout<<'\n';""")
    s=change(s,'Task t(seed,0);t.target=t.sym[3];','audit={}; Task t(seed,0);t.target=t.sym[3];')
    s=change(s,"cerr<<seed<<','<<omit","cout<<\"triple,\"<<design<<','<<seed<<','<<omit")
    s=change(s,r"<<err<<'\n';",r"<<err<<','<<height(p);auditColumns(cout);cout<<'\n';")
    s=s[:s.index('int main(')]+r"""int main(int argc,char**argv){
    assert(argc==4);
    gate='K';setMode(-2);int q=0;
    while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
    assert(q==50);cout<<setprecision(13);design=argv[3][0];
    for(int seed=atoi(argv[1]);seed<atoi(argv[2]);seed++){
        for(int d:{0,1,2,4,7,8,9,16,32})pairRun(seed,"d"+to_string(d),"AB","BA",d);
        pairRun(seed,"tailA","AABA","ABAA",0);
        pairRun(seed,"tailB","AABB","ABAB",0);
        """+s[s.index('vector<string> all='):]
    s=change(s,'void pairRun(', 'void pairImpl(')
    s=change(s,'int main(',r"""
void pairRun(int seed,string key,string aa,string bb,int d){
    try{pairImpl(seed,key,aa,bb,d);}
    catch(NonFinite&){
        assert(audit.bad && d>0 && !breakEdge && aa=="AB");
        cout<<"pair,"<<design<<','<<key<<','<<seed;
        for(int j=0;j<16;j++)cout<<",0";  // fail every binary criterion
        for(int j=0;j<14;j++)cout<<",-1"; // unavailable continuous and ancillary tests
        cout<<','<<audit.peak<<','<<audit.worst<<",1\n";
    }
}
int main(""")
    (b/'main.cpp').write_text(s)
    sp.run(['g++','-std=c++17','-O3','-DDIM=48','-Wall','-Wextra','-Wno-unused-parameter',
            '-I',b,'-I',here,b/'main.cpp','-o',b/'run'],check=True)

columns={
'pair':'arm,case,seed,common,read,swapRead,zeroReadFails,restored,old,learn,swapLearn,zeroLearnFails,keep,reading,writing,joint,single,hit,hold,genF,genG,dz,errZ,update,errUpdate,selfGain,crossGain,predGain,errGain,cutOK,cutF,cutG,back,peak,worst,bad',
'triple':'arm,seed,omit,special,position,polarity,common,old,fBranch,gBranch,f,g,joint,errAffine,height,peak,worst,bad',
'time':'arm,seed,d,common,f,g,joint'}
stages={'dev':(1833901,4,'LHCR'),'old':(1820101,256,'L'),'test':(1834101,256,'LHCR')}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('stage',choices=stages)
    parser.add_argument('output',type=Path)
    parser.add_argument('--jobs',type=int,default=4)
    parser.add_argument('--headers',type=Path,help='reuse the two verified local/build.py headers')
    args=parser.parse_args()
    output=args.output.resolve()
    if here.parents[4] in (output,*output.parents):
        raise ValueError('Use a private output directory outside the repository')
    output.mkdir(exist_ok=True,parents=True)
    seed,count,arms=stages[args.stage]
    cuts=checked(here.parent/'forget/cuts.txt','4c0d6fc83e871d0976c77f41f1dda532d8287516d70a2cfd253df00be3f39518')
    with tempfile.TemporaryDirectory() as tmp:
        b=Path(tmp)
        build(b,args.headers)
        def run(job):
            start,arm=job
            r=sp.run([b/'run',str(start),str(start+4),arm],input=cuts,capture_output=True,text=True)
            assert r.returncode==0 and not r.stderr,r.stderr[-500:]
            part={name:[] for name in columns}
            for line in r.stdout.splitlines(keepends=True):
                name,row=line.split(',',1)
                assert row.startswith(arm+',') and row.count(',')==columns[name].count(',')
                part[name].append(row)
            assert list(map(len,part.values()))==[44,96,132]
            return part
        jobs=[(n,a) for n in range(seed,seed+count,4) for a in arms]
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            rows=list(pool.map(run,jobs))
        for name,header in columns.items():
            dest=output/(args.stage+'-'+name+'.csv')
            data=(header+'\n'+''.join(''.join(x[name]) for x in rows)).encode()
            dest.write_bytes(data)
            print(dest.name,len(data.splitlines())-1,sha256(data).hexdigest())
if __name__=='__main__':
    main()
