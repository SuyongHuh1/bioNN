from pathlib import Path
import subprocess as sp,concurrent.futures as cf,sys
root=Path('../bioF7Q3Relay8')
prefix=(root/'study.cpp').read_text().split('  cout<<"stats,')[0]
k=Path('../bioF7Q3Relay10/tail.inc').read_text().split('  State orig')[0]
args=Path('../bioF7S3/r10.txt').read_text().split()+' DLY 0 DM 26 AGE .5 SC 8'.split()
def build(name,s):
    Path(name+'.cpp').write_text(s)
    sp.run(['g++','-I'+str(root),'-std=c++17','-march=native','-O3','-ffast-math',name+'.cpp','-o',name],check=True)
def one(z):
    i,a=z
    exe={'D':'diag','G':'gate'}.get(a,'base')
    m={'B':2,'C':4,'D8':8}.get(a,1)
    opts=['EP','1'] if a=='P' else ['ETA',str(.04/m),'PAY',str(.035/m)]
    f=Path(f'{i}{a}.log')
    p=sp.run(['./'+exe,str(i),'E']+args+opts,capture_output=True,text=True)
    assert p.returncode in (0,2)
    f.write_text(p.stdout)
    return ''.join(f'{i},{a},'+r+'\n' for r in p.stdout.splitlines())
if __name__=='__main__':
    dst,n,count,*arms=sys.argv[1:]
    if any(a not in ('G','D') for a in arms):build('base',prefix+k+Path('tail.inc').read_text())
    with cf.ThreadPoolExecutor(8) as pool:
        jobs=[(i,a) for a in arms for i in range(int(n),int(n)+int(count))]
        for a in arms:
            out=''.join(pool.map(one,[z for z in jobs if z[1]==a]))
            Path(dst+a+'.csv').write_text(out)
            print(dst,a,flush=True)
