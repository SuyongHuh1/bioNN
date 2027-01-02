"""Reuse the T build, all contact learning code and the exact sequence schedules."""
from pathlib import Path
import sys,subprocess as sp, tempfile, argparse, importlib.util
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
here=Path(__file__).resolve().parent
prev=here.parent/'sequence'
assert sha256((prev/'run.py').read_bytes()).hexdigest()=='777617a2e1cefab8ad53a6ad29470cc38cd17c9d984e823f9bd1b2ddd30ab4a4'
spec=importlib.util.spec_from_file_location('prior',prev/'run.py')
prior=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
modes=prior.old.modes
stages={'dev':(1870101,8),'test':(1871101,256)}
pairkeys='seed,cell,kind,omit,phase,d'
cols={'f':pairkeys+',start,N,A,B,AA,AB,BA,BB,first,peak,worst,okpath',
      'g':pairkeys+',event,h,fixed,need,y0,y1,fOK,nativeEq,nativeG,nativeZ,nativeW,nativeRight,post,write,active,postStep,scoreGap,forcedDiff,correct,wrong,full,bGap,bDiff,bRight,bWrong,bFull,clampOK,balancedPath',
      'failure':'seed,cell'}
def build(b,headers,source='experiment.cpp'):
    (b/'event.cpp').write_bytes((prior.prev/'event.cpp').read_bytes())
    code=modes.check(prev/'sequence.cpp','aaa211bb93dac1310fcfbe2c8b44678a9d9b8c1462ee50a59c28e8b0e5eb601a')
    (b/'schedule.cpp').write_text(code[:code.index('struct Sample{')])
    (b/'modes.cpp').write_text('int main(){return 0;}\n')
    modes.build(b,headers)
    orig=b/'contacts_model.hpp'
    h=modes.change(orig.read_text(),'#include "cell.hpp"','#include "cell.hpp"\n#include "leak.hpp"')
    h=modes.change(h,'advanceState(z,base.u.data()+a*DIM,strength);',
                   'nextVoltage(z,base.u.data()+a*DIM,strength,h[g]);')
    orig.write_text(h)
    (b/'modes.cpp').write_bytes((here/source).read_bytes())
    sp.run(['g++','-std=c++17','-O3','-DDIM=48','-Wall','-Wextra','-Wno-unused-parameter',
            '-I',b,'-I',here,'-I',modes.here,b/'main.cpp','-o',b/'run'],check=True)
    return modes.check(here.parent/'forget/cuts.txt','4c0d6fc83e871d0976c77f41f1dda532d8287516d70a2cfd253df00be3f39518')
def main():
    p=argparse.ArgumentParser()
    p.add_argument('stage',choices=stages)
    p.add_argument('out',type=Path)
    p.add_argument('--headers',type=Path)
    p.add_argument('--jobs',type=int,default=4)
    args=p.parse_args()
    dest=args.out.resolve()
    assert here.parents[4] not in (dest,*dest.parents)
    dest.mkdir(exist_ok=True,parents=True)
    start,n=stages[args.stage]
    with tempfile.TemporaryDirectory() as tmp:
        b=Path(tmp)
        cuts=build(b,args.headers)
        def worker(i):
            r=sp.run([b/'run',str(i),str(i+1)],input=cuts,text=True,capture_output=True)
            assert not r.returncode and not r.stderr,(i,r.stderr[-600:])
            data={k:[] for k in cols}
            for line in r.stdout.splitlines(keepends=True):
                k,v=line.split(',',1)
                assert v.count(',')==cols[k].count(','),(k,v)
                data[k].append(v)
            if data['failure']:
                for k in ['f','g']:data[k]=[]
            else:
                assert len(data['f'])==520 and len(data['g'])==192,[len(data[k]) for k in cols]
            return data
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            out=list(pool.map(worker,range(start,start+n)))
        for k,h in cols.items():
            name=args.stage+'-'+k+'.csv'
            raw=(h+'\n'+''.join(''.join(a[k]) for a in out)).encode()
            (dest/name).write_bytes(raw)
            print(name,len(raw.splitlines())-1,sha256(raw).hexdigest())
if __name__=='__main__':
    main()
