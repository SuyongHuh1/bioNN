from pathlib import Path
import subprocess as sp,csv,sys
# Rebuild the unchanged Relay14 program in a temporary directory.
import tempfile
r14=Path('../bioF7Q3Relay14')
args=Path('../bioF7S3/r10.txt').read_text().split()+' DLY 0 DM 26 AGE .5 SC 8'.split()
with tempfile.TemporaryDirectory(dir='.') as t:
    t=Path(t).resolve()
    src=(r14/'run.py').read_text().split('def job(')[0]
    exec(src.replace("Path('tail.inc')","(r14/'tail.inc')").replace("Path('meter.hpp')","(t/'meter.hpp')").replace("build('study14',","build(str(t/'study14'),"))
    for i in [491005]:
        data=sp.check_output([str(t/'study14'),str(i),'E']+args,cwd=t,text=True)
        a=list(csv.reader(data.splitlines()))
        b=list(csv.DictReader((r14/'states491.csv').read_text().splitlines()))
        def hits(rows,g,t):
            s=[list(map(int,l[3:])) for l in rows if l[0]==g and l[2]==t]
            return [len(s),sum(sum(x[:10])>sum(x[10:]) for x in s),sum(sum(x[:10])<sum(x[10:]) for x in s),sum(sum(x)==0 for x in s)]
        for l in b:
            if int(l['seed'])==i and l['arm'] in ('early','late','buf'):
                old=[int(l['n'])]+[round(float(l[k])*int(l['n'])/100) for k in ['hit','wrong','silent']]
                now=hits(a,l['group'],l['arm'])
                print(i,l['group'],l['arm'],old,now,old==now)
