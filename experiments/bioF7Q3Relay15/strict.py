from pathlib import Path
import subprocess as sp,concurrent.futures as cf
args=Path('../bioF7S3/r10.txt').read_text().split()+' DLY 0 DM 26 AGE .5 SC 8'.split()
def job(k):
    f=Path('../bioF7Q3Relay14/study14.cpp' if k==14 else 'study15.cpp')
    sp.run(['g++','-O3','-std=c++17','-march=native','-fno-fast-math','-ffp-contract=off',str(f),'-o',f'strict{k}'],check=True)
    rows=sp.check_output([f'./strict{k}','491005','E']+args,text=True).splitlines()
    res={}
    for x in rows:
        l=x.split(',')
        if k==14 and l[2] in ['early','late','buf']:
            v=list(map(int,l[3:]));res[l[0],l[1],l[2]]=(sum(v[:10]),sum(v[10:]))
        if k==15 and len(l)==6 and l[3] in ['base','all']:res[l[0],l[1],'buf' if l[3]=='all' else 'early' if l[2]=='5' else 'late']=tuple(map(int,l[4:]))
    return res
with cf.ThreadPoolExecutor(2) as pool:a,b=pool.map(job,[14,15])
assert len(a)==len(b)==384
for t in ['early','late','buf']:
    print(t,'exact channel counts matched',sum(v==b[k] for k,v in a.items() if k[-1]==t),'of 128')
