"""Test fresh seeds. The only new manipulation occurs at evaluation."""
import run,sys,subprocess as sp,tempfile
from hashlib import sha256
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
import argparse
here=run.here
def source():
    m=run.check(here/'modes.cpp','56e1cb30c979c79bd929dc7b51682ac0b990a99b06f103b68f920de3dffcf9a6')
    d=(here/'diagnose.cpp').read_text()
    m=m[:m.index('int main(')]
    m=run.change(m,'void experiment(',d[:d.index('int main(')]+'\nvoid experiment(')
    m=run.change(m,'array<Result,33> r;', 'array<Result,33> r;array<Change,7> values{};bool fail=false;')
    m=run.change(m,'v.g&=test(normal,t,a,CHANGE,y,w);',r'''if(d==8)diagnose(t,side,base.m,opp.m,normal,y,w,a,values);
                v.g&=test(normal,t,a,CHANGE,y,w);''')
    m=m[:m.index('        for(int d=0;d<=32;d++){\n            assert(r[d].clearHits')]
    return m+r'''
    }catch(NonFinite&){cutEdge=false;fail=true;}
    string names[]={"intact","inactive","active","random","full","moveU","moveV"};
    for(int j=0;j<7;j++){
        auto &z=values[j];
        bool hit=z.path&&z.f&&z.g&&!fail,rev=z.path&&z.rf&&z.rg&&!fail;
        if(!fail&&j==0)assert(hit==r[8].ok());
        assert(!(rev&&hit));
        cout<<seed<<','<<design<<','<<names[j]<<','<<z.size<<','<<z.move<<','<<z.after
            <<','<<(!fail&&z.path)<<','<<hit<<','<<rev<<','<<fail<<'\n';
    }
}
'''+d[d.index('int main('):]
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('output',type=Path)
    parser.add_argument('--jobs',type=int,default=4)
    parser.add_argument('--headers',type=Path)
    args=parser.parse_args()
    dest=args.output.resolve()
    assert here.parents[4] not in (dest,*dest.parents)
    dest.mkdir(parents=True,exist_ok=True)
    cuts=run.check(here.parent/'forget/cuts.txt','4c0d6fc83e871d0976c77f41f1dda532d8287516d70a2cfd253df00be3f39518')
    with tempfile.TemporaryDirectory() as tmp:
        b=Path(tmp)
        (b/'modes.cpp').write_text(source())
        run.build(b,args.headers)
        def work(job):
            start,a=job
            r=sp.run([b/'run',str(start),str(start+8),a],input=cuts,text=True,capture_output=True)
            assert r.returncode==0 and not r.stderr,(job,r.stderr[-500:])
            assert len(r.stdout.splitlines())==56
            return r.stdout
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            data='seed,arm,intervention,size,moved,dist,path,normal,reverse,bad\n'+''.join(pool.map(work,
                [(i,a) for i in range(1843101,1843357,8) for a in 'ATSU']))
        (dest/'diagnosis.csv').write_text(data)
    report(dest)
def report(dest):
    p=pd.read_csv(dest/'diagnosis.csv')
    assert len(p)==256*4*7 and not p.duplicated(['arm','seed','intervention']).any()
    print('diagnosis.csv',len(p),sha256((dest/'diagnosis.csv').read_bytes()).hexdigest())
    for a,x in p.groupby('arm'):
        rows=x.set_index(['seed','intervention']).sort_index()
        get=lambda k:rows.xs(k,level=1)
        intact=get('intact').normal
        assert get('full').reverse.equals(intact)
        assert get('inactive')['size'].equals(get('random')['size'])
        print(a,'n path normal reverse neither bad | normal reverse among initially correct | mean replaced cells')
        for k in ['intact','inactive','active','random','full','moveU','moveV']:
            z=get(k)
            def info(label,m):
                valid=m[intact.loc[m.index]==1]
                print(label,len(m),m.path.sum(),m.normal.sum(),m.reverse.sum(),
                      len(m)-m.normal.sum()-m.reverse.sum(),m.bad.sum(),'|',valid.normal.sum(),
                      valid.reverse.sum(),'|',round(m['size'].mean(),3))
            info(k,z)
            if k.startswith('move'):
                for j,m in z.groupby('moved'):info('  moved='+str(j),m)
if __name__=='__main__':
    main()
