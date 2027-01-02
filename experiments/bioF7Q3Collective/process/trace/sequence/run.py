"""Build precisely the preceding Modes T cell outside the working tree."""
import sys, tempfile, subprocess as sp, argparse, importlib.util
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
here=Path(__file__).resolve().parent
prev=here.parent/'contingency'
assert sha256((prev/'run.py').read_bytes()).hexdigest()=='0ce093820d6ee18911bd01908036e046f7c3d0eb1b64146fcef59fd7e848c3cf'
spec=importlib.util.spec_from_file_location('contingency',prev/'run.py')
old=importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
old.checked(prev/'event.cpp','87e3248cbb826b599bb8e92501fd25e05bdff21c1916956effc4c190ba483781')
stages={'dev':(1860101,8),'test':(1861101,256)}
key='seed,kind,arm,omit,start,phase,d'
word='N A B AA AB BA BB AAA AAB ABA ABB BAA BAB BBA BBB'.split()
columns={'trial':key+','+','.join(word)+',branch,peak,worst',
         'causal':key+',need,fPair,erased,diffWorld,sameF,nativeG,nativeWrite,postDiff,writeDiff,select,recover,correct,worldFixed,low,high',
         'failure':'seed'}
def build(b,headers,src='sequence.cpp'):
    (b/'event.cpp').write_bytes((prev/'event.cpp').read_bytes())
    (b/'modes.cpp').write_bytes((here/src).read_bytes())
    old.modes.build(b,headers)
    return old.modes.check(here.parent/'forget/cuts.txt','4c0d6fc83e871d0976c77f41f1dda532d8287516d70a2cfd253df00be3f39518')
def main():
    p=argparse.ArgumentParser()
    p.add_argument('stage',choices=stages)
    p.add_argument('out',type=Path)
    p.add_argument('--headers',type=Path)
    p.add_argument('--jobs',type=int,default=4)
    args=p.parse_args()
    dest=args.out.resolve()
    assert here.parents[4] not in (dest,*dest.parents)
    dest.mkdir(parents=True,exist_ok=True)
    start,n=stages[args.stage]
    with tempfile.TemporaryDirectory() as tmp:
        b=Path(tmp)
        cuts=build(b,args.headers)
        def worker(i):
            r=sp.run([b/'run',str(i),str(i+1)],input=cuts,capture_output=True,text=True)
            assert not r.returncode and not r.stderr,(i,r.stderr[-500:])
            data={k:[] for k in columns}
            for line in r.stdout.splitlines(keepends=True):
                k,v=line.split(',',1)
                assert v.count(',')==columns[k].count(',')
                data[k].append(v)
            if data['failure']:
                data.update(trial=[],causal=[])
            else:
                assert len(data['trial'])==400 and len(data['causal'])==160
            return data
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            out=list(pool.map(worker,range(start,start+n)))
        for k,h in columns.items():
            name=args.stage+'-'+k+'.csv'
            raw=(h+'\n'+''.join(''.join(a[k]) for a in out)).encode()
            (dest/name).write_bytes(raw)
            print(name,len(raw.splitlines())-1,sha256(raw).hexdigest())
if __name__=='__main__':
    main()
