"""Change only the stimulus schedule and recorded rows. Reuse suite.cpp."""
from run import modes,here,Path,tempfile,sp,ThreadPoolExecutor,argparse,cols
import pandas as pd
p=argparse.ArgumentParser()
p.add_argument('folder',type=Path)
p.add_argument('--headers',type=Path)
p.add_argument('--jobs',type=int,default=4)
p.add_argument('--stats-only',action='store_true')
args=p.parse_args()
dest=args.folder.resolve()
assert here.parents[4] not in (dest,*dest.parents)
dest.mkdir(parents=True,exist_ok=True)
raw=dest/'dose.csv'
if not args.stats_only:
    with tempfile.TemporaryDirectory() as tmp:
        b=Path(tmp)
        (b/'event.cpp').write_bytes((here/'event.cpp').read_bytes())
        s=(here/'suite.cpp').read_text()
        s=modes.change(s,'void experiment(int seed){','int schedule;\nvoid experiment(int seed){')
        s=modes.change(s,'for(int kind=0;kind<4;kind++){','''Grid fixed=v;
        for(int k=1;k<4;k++)fixed[k]=v[0];
        auto repeatPhase=[&](Duo& models,const Grid& original,const Task& task,int kind,int phase,bool mix){
            for(int j=0;j<max(schedule,1);j++){
                Task q=task;
                q.seed+=j*65537;
                trainF(models,schedule?original:fixed,q,kind,phase,mix);
            }
        };
        for(int kind=0;kind<3;kind++){''')
        s=s.replace('trainF(worlds,','repeatPhase(worlds,').replace('trainF(control,','repeatPhase(control,')
        assert s.count('repeatPhase(')==3
        s=s[:s.index('    for(int k=0;k<ND;k++){\n        cout<<"base')] + '''
    for(int k:{0,4})for(int kind=0;kind<3;kind++)for(int start:{0,1})for(int phase:{1,2,3}){
        cout<<schedule<<',';
        results[kind][phase-1][start][k].emit(seed,kind,start,phase,ds[k],fail);
    }
}
''' + s[s.index('int main'):]
        s=modes.change(s,'seed++)experiment(seed);','seed++)for(int a:{1,16,0}){schedule=a;experiment(seed);}')
        (b/'modes.cpp').write_text(s)
        modes.build(b,args.headers)
        cuts=modes.check(here.parent/'forget/cuts.txt','4c0d6fc83e871d0976c77f41f1dda532d8287516d70a2cfd253df00be3f39518')
        def worker(i):
            r=sp.run([b/'run',str(i),str(i+2),'T'],input=cuts,capture_output=True,text=True)
            assert r.returncode==0 and not r.stderr,(i,r.stderr[-400:])
            assert len(r.stdout.splitlines())==216
            return r.stdout.replace(',trial,',',')
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            rows=list(pool.map(worker,range(1852101,1852357,2)))
        raw.write_text('schedule,'+cols['trial']+'\n'+''.join(rows))
x=pd.read_csv(raw)
assert len(x)==256*108 and x.seed.nunique()==256 and not x.duplicated(list(x.columns[:7])).any()
x['f']=x.neutral+x.retain+x.change
x['F']=x.f.eq(6)&x.path.eq(6)&x.bad.eq(0)
x['FG']=x.F&x.via.eq(6)
x['FD']=x.F&x.direct.eq(6)
print('N 256. Schedule 0 is fixed d=0 at 1x. Shuffled replaces phase 2 only.')
print('task schedule F FG FD scrambledF scrambledFG F(d0) F(d3) phase1F phase2F bad | %N keep modify totalF')
for k in ['set','flip']:
    counts={}
    for a in [1,16,0]:
        t=x[x.kind.str.startswith(k)&x.schedule.eq(a)]
        s=t[t.phase!=3]
        def score(rows):
            z=rows.groupby('seed')[['F','FG','FD']].min()
            assert len(z)==256
            return z
        counts[a]=score(s)
        print(k,a,*counts[a].sum(),*score(t[t.phase!=2]).sum()[:2],
              *(score(s[s.d==d]).F.sum() for d in [0,3]),*(score(s[s.phase==j]).F.sum() for j in [1,2]),
              t[t.bad!=0].seed.nunique(),'|',*(round(50*s[c].mean(),3) for c in ['neutral','retain','change']),round(100*s.f.mean()/6,3))
    for a in [16,0]:
        for col in ['F','FG']:
            diff=counts[a][col].astype(int)-counts[1][col].astype(int)
            print(k,a,'vs 1',col,'gained lost',diff.eq(1).sum(),diff.eq(-1).sum())
