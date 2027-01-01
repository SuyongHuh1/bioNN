"""python3 run.py BUILD_DIR dev|old|test OUTPUT_DIR"""
import sys, subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256

here=Path(__file__).resolve().parent
build=Path(sys.argv[1]).resolve()
stage=sys.argv[2]
out=Path(sys.argv[3]).resolve()
out.mkdir(exist_ok=True,parents=True)
arms,lo,n={'dev':('ODKLFSCHZ',70001,4),'old':('OL',69101,128),'test':('ODKLFSCHZ',70101,128)}[stage]
header=('arm,seed,prior,d,age,W0,Wrest,Brest,W,base,direct,step,all20,u2,pre,F,XF,ZF,PF,YF,'
        'opposite,priorG,hit,end,dz,trainOK,I,XI,ZI,legacyI,legacyXI,changed,held,Ionly,'
        'R,XR,ZR,Ronly,self,cross,gain,error,maxFactor\n')
def run(job):
    a,s=job
    exe=build/('reference' if a in 'ODK' else 'contacts')
    noise=int(stage!='old' and a in 'OL')
    with (here.parent/'forget/cuts.txt').open() as inp:
        d=subprocess.check_output([exe,a,str(s),str(s+4),str(noise)],stdin=inp)
    assert d.count(b'\n')==44*(1+noise)
    return d

if __name__=='__main__':
    jobs=[(a,s) for s in range(lo,lo+n,4) for a in arms]
    path=out/(stage+'.csv')
    with path.open('wb') as f,ThreadPoolExecutor(max_workers=8) as pool:
        f.write(header.encode())
        for data in pool.map(run,jobs):
            f.write(data)
    print(stage,len(jobs),sha256(path.read_bytes()).hexdigest())
    if stage=='old':
        subprocess.run([sys.executable,here/'verify.py',path],check=True)
