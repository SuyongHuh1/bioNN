"""Compile the unchanged Modes cell and the independent assignment schedules."""
from pathlib import Path
import sys,tempfile,subprocess as sp,argparse,importlib.util
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256

here=Path(__file__).resolve().parent
m=here.parent/'modes'
def checked(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest,path
checked(m/'run.py','f1916844cd8cb86042bc47a555fa4676344e34c66ded49451d8cbe2d24211e69')
checked(m/'cell.hpp','e27c8e635b559a51fda5f426441953e2897a2f801ac27c5818ac21c86930cd76')
spec=importlib.util.spec_from_file_location('modes',m/'run.py')
modes=importlib.util.module_from_spec(spec)
spec.loader.exec_module(modes)
arms='TASLRW'
stages={'dev':(1850901,8),'test':(1851101,256)}
audit=',peak,worst,used,calls,bad'
cols={'trial':'arm,seed,kind,start,phase,d,path,neutral,retain,change,branch,direct,via,swap,firstDiff,zDiff,writeDiff,update,delta,contrast'+audit,
      'base':'arm,seed,d,f,direct,via'+audit,
      'state':'arm,seed,d,event,history,bad,'+','.join('z'+str(j) for j in range(48))}
def build(b,h):
    (b/'event.cpp').write_bytes((here/'event.cpp').read_bytes())
    (b/'modes.cpp').write_bytes((here/'suite.cpp').read_bytes())
    modes.build(b,h)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('stage',choices=stages)
    p.add_argument('folder',type=Path)
    p.add_argument('--headers',type=Path)
    p.add_argument('--jobs',type=int,default=4)
    a=p.parse_args()
    root=a.folder.resolve()
    assert here.parents[4] not in (root,*root.parents)
    root.mkdir(parents=True,exist_ok=True)
    cuts=modes.check(here.parent/'forget/cuts.txt','4c0d6fc83e871d0976c77f41f1dda532d8287516d70a2cfd253df00be3f39518')
    start,n=stages[a.stage]
    with tempfile.TemporaryDirectory() as tmp:
        b=Path(tmp)
        build(b,a.headers)
        def worker(job):
            i,c=job
            r=sp.run([b/'run',str(i),str(i+4),c],input=cuts,capture_output=True,text=True)
            assert r.returncode==0 and not r.stderr,(job,r.stderr[-400:])
            part={k:[] for k in cols}
            for line in r.stdout.splitlines(keepends=True):
                k,v=line.split(',',1)
                assert v.startswith(c+',') and v.count(',')==cols[k].count(','),line
                part[k].append(v)
            assert list(map(len,part.values()))==[768,32,48]
            return part
        with ThreadPoolExecutor(max_workers=a.jobs) as pool:
            results=list(pool.map(worker,[(i,c) for i in range(start,start+n,4) for c in arms]))
        for k,header in cols.items():
            out=root/(a.stage+'-'+k+'.csv')
            data=(header+'\n'+''.join(''.join(x[k]) for x in results)).encode()
            out.write_bytes(data)
            print(out.name,len(data.splitlines())-1,sha256(data).hexdigest())
if __name__=='__main__':
    main()
