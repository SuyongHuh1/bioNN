"""Build the existing L, verify headers and write private per-seed files to an explicit directory."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import argparse,subprocess as sp,sys,tempfile

here=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('stage',choices=['dev','test'])
parser.add_argument('output',type=Path)
parser.add_argument('--jobs',type=int,default=4)
args=parser.parse_args()
output=args.output.resolve()
if here.parent in (output,*output.parents):
    raise ValueError('Use a private output directory outside the tracked experiment')
output.mkdir(exist_ok=True,parents=True)
seed,count=(1819901,4) if args.stage=='dev' else (1820101,256)
pairs='arm,case,seed,common,read,swapRead,zeroReadFails,restored,old,learn,swapLearn,zeroLearnFails,keep,reading,writing,joint,single,hit,hold,genF,genG,dz,errZ,update,errUpdate,selfGain,crossGain,predGain,errGain'
triples='seed,omit,special,position,polarity,common,old,fBranch,gBranch,f,g,joint,errAffine'
def check(fname,wanted):
    assert sha256(fname.read_bytes()).hexdigest()==wanted, fname
with tempfile.TemporaryDirectory() as tmp:
    b=Path(tmp)
    sp.run([sys.executable,here.parent/'local/build.py',b],check=True)
    cuts=here.parent/'forget/cuts.txt'
    check(cuts,'4c0d6fc83e871d0976c77f41f1dda532d8287516d70a2cfd253df00be3f39518')
    check(b/'contacts_model.hpp','6a476646c81e5d9a72cef2c6d4bfcbf5cf372b6a4ad1849410a302ab3399841c')
    check(b/'task.hpp','c1bb1132a1a613e10c5a94fd8800b69b98db74b85798cd42ae8f24859c495523')
    sp.run(['g++','-std=c++17','-O3','-DDIM=48','-Wall','-Wextra','-Wno-unused-parameter',
            '-I',b,here/'through.cpp','-o',b/'through'],check=True)
    def run(start):
        r=sp.run([b/'through',str(start),str(start+4)],input=cuts.read_bytes(),capture_output=True)
        assert r.returncode==0,r.stderr[-500:]
        assert r.stdout.count(b'\n')==40 and r.stderr.count(b'\n')==96
        return r.stdout,r.stderr
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        rows=list(pool.map(run,range(seed,seed+count,4)))
    for j,(name,header) in enumerate([('pairs',pairs),('triples',triples)]):
        dest=output/(args.stage+'-'+name+'.csv')
        data=(header+'\n').encode()+b''.join(x[j] for x in rows)
        dest.write_bytes(data)
        print(dest.name,len(data.splitlines())-1,sha256(data).hexdigest())
