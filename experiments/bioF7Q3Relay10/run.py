from pathlib import Path
import subprocess as sp,concurrent.futures as cf
root=Path('../bioF7Q3Relay8')
sp.run(['python3','prepare.py'],cwd=root,check=True)
s=(root/'study.cpp').read_text().split('  cout<<"stats,')[0]
Path('ten.cpp').write_text(s+Path('tail.inc').read_text())
sp.run(['g++','-I'+str(root),'-std=c++17','-march=native','-O3','-ffast-math','ten.cpp','-o','ten'],check=True)
args=Path('../bioF7S3/r10.txt').read_text().split()+' DLY 0 DM 26 AGE .5 SC 8'.split()
def job(i):
    v=sp.check_output(['./ten',str(i),'E']+args,text=True)
    Path(str(i)+'.log').write_text(v)
    return ''.join(str(i)+','+r+'\n' for r in v.splitlines())
with cf.ThreadPoolExecutor(8) as pool:
    for i in (486000,487000):
        data=''.join(pool.map(job,range(i,i+16)))
        for key in ['test','trace']:
            Path(f'{key}{i//1000}.csv').write_text(''.join(r+'\n' for r in data.splitlines() if r.split(',')[1]==key))
