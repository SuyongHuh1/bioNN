from pathlib import Path
import subprocess as sp,concurrent.futures as cf,csv,statistics as st
from analyze import read,ci
src=Path('study15.cpp').read_text()
assert '={0,GT,GT+7,GT+16}' in src
src=src.replace('={0,GT,GT+7,GT+16}','={0,9,GT+7,GT+16}')
Path('shift.cpp').write_text(src.split('  double err=0')[0]+' }catch(Burst&){return 2;}\n}\n')
args=Path('../bioF7S3/r10.txt').read_text().split()+' DLY 0 DM 26 AGE .5 SC 8'.split()
sp.run('g++ -std=c++17 -O3 -march=native -ffast-math shift.cpp -o shift'.split(),check=True)
def job(i):
    return [(i,*r[1:]) for r in csv.reader(sp.check_output(['./shift',str(i),'E']+args,text=True).splitlines())]
with cf.ThreadPoolExecutor(8) as pool:
    data=[z for batch in pool.map(job,range(492000,492016)) for z in batch]
with open('shift.csv','w') as file:
    w=csv.writer(file);w.writerow('seed r pathIndex fast ctrlF mid ctrlM slow ctrlS'.split());w.writerows(data)
for j,k,l in [(1,1,0),(3,2,1),(0,2,1),(4,0,1)]:
    for r in ('0','5','40'):
        p=['AB','gB','AY','gY','BY'][j]
        orig=[[float(a[t])*1000 for t in ('fast','mid','slow')] for a in csv.DictReader(Path('weights492.csv').read_text().splitlines()) if a['path']==p and a['r']==r]
        new=[[float(x)*1000 for x in v[::2]] for i,b,c,*v in data if b==r and int(c)==j]
        assert len(orig)==len(new)==16
        if r=='0':assert orig==new
        delta=[(y[k]-y[l])-(x[k]-x[l]) for x,y in zip(orig,new)]
        def show(rows):return [round(st.mean(x),3) for x in zip(*rows)]
        print(p,r,show(orig),'->',show(new),ci(delta))
