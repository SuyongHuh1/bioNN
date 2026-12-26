from pathlib import Path
import subprocess as sp,concurrent.futures as cf,sys
args=Path('../bioF7S3/r10.txt').read_text().split()+' DLY 0 DM 26 AGE .5 SC 8'.split()
name=sys.argv[1]
sp.run(['g++','-I../bioF7S3','-std=c++17','-O3','-march=native','-fno-fast-math','-ffp-contract=off',name+'.cpp','-o',name],check=True)
def run(job):
    return sp.check_output(['./'+name]+list(map(str,job))+args,text=True)
jobs=[(i,) for i in range(493000,493016)] if name=='dual' else [(i,g) for i in range(492000,492008) for g in (14,9)]
with cf.ThreadPoolExecutor(8) as p:Path(name+'.csv').write_text(''.join(p.map(run,jobs)))
