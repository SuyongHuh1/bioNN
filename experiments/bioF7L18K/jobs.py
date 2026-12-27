import concurrent.futures as cf,os,subprocess as sp,time,sys
from pathlib import Path
d=Path(sys.argv[1]).resolve()
base='DIR 1 WIDE 1 LO 0 HI 4 KEEP 0 RACE 1 RF .1 FAST 1 KT 8 CAP 4096 TL 128 DEP 4 MD 5 NB 16 RD 32 GP 24 END 46 CH 2'.split()
jobs=[(seed,mode,arm,p,c) for c in (0,8) for p in ('.001','.003') for mode in ('AB','B','mix') for arm in ('K','S','U','KU','B0','R') for seed in range(89030,89034) if arm!='R' or (c==0 and p=='.001')]
def one(job):
 seed,mode,arm,p,c=job
 name='-'.join(map(str,job))
 dest=d/(name+'.csv')
 if dest.exists():return
 tic=time.monotonic()
 args=[str(d/'run'),str(seed),*base,'PG',p,'PRT',str({'K':1,'KU':1,'S':3}.get(arm,0)),'QP',str(4 if 'U' in arm else 0),'NOIN',str(int(arm=='R'))]
 r=sp.run(args,env=dict(os.environ,MODE=mode,ARM=arm,LIMIT=str(c)),stdout=sp.PIPE,check=True)
 assert b'stream' in r.stdout
 dest.write_bytes(r.stdout)
 print(name,round(time.monotonic()-tic,2),flush=True)
with cf.ThreadPoolExecutor(8) as pool:list(pool.map(one,jobs))
print('done',len(jobs))
