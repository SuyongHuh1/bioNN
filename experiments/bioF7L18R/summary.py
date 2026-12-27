"""Audit every endpoint and produce seed-level descriptive tables from original stdout."""
import csv, itertools, statistics as st
from pathlib import Path

refs={'teacher':dict(B=64.5,K=84.2,U=93.4,KU=91.4,F=74.6,FU=83.0),
      'noteacher':dict(B=17.4,K=73.8,U=40.2,KU=77.7,F=56.2,FU=65.4,R=64.1)}
def read(rows):
    counts={}
    for row in rows:
        d,m,kind,s,t,r,l,*values=row
        key=(d,m,kind,int(s),int(t),int(r),int(l))
        assert key not in counts,key
        assert kind=='L' or (d=='noteacher' and kind=='P')
        assert len(values)==(11 if kind=='L' else 2)
        if kind=='L':
            assert int(values[1])==32 and 0<=int(values[0])<=32
        counts[key]=values
    return counts
def report(rows):
    counts=read(rows)
    seedrows=[]; summary=[]
    for d,start in [('teacher',88000),('noteacher',89030)]:
        for m,ref in refs[d].items():
            scores=[]; writes=[]; rejected=[]
            for s in range(start,start+4):
                trials=[]
                for t,r,l in itertools.product((0,5),(0,1),(0,128,1024,4096)):
                    v=counts.pop((d,m,'L',s,t,r,l))
                    if d=='noteacher': counts.pop((d,m,'P',s,t,r,l))
                    if l==4096: trials.append(list(map(int,v)))
                acc=sum(v[0] for v in trials)/128*100
                w=st.mean(v[2] for v in trials)
                rej=st.mean(v[9] for v in trials)
                scores.append(acc);writes.append(w);rejected.append(rej)
                seedrows.append([d,m,s,acc,w,rej])
            a=st.mean(scores)
            summary.append([d,m,ref,a,round(a-ref,6),st.mean(writes),st.mean(rejected),min(scores),max(scores)])
    assert not counts
    for name,h,items in [('seeds','task,mode,seed,accuracy_pct,W,rej',seedrows),
                         ('summary','task,mode,reference_pct,observed_pct,diff_pp,W,rej,min_pct,max_pct',summary)]:
        with open(name+'.csv','w') as file:
            file.write(h+'\n')
            csv.writer(file,lineterminator='\n').writerows(items)
if __name__=='__main__':
    import sys
    if '--collect' in sys.argv:
        lines=[]
        for task,lo in [('teacher',88000),('noteacher',89030)]:
            for mode in refs[task]:
                for seed in range(lo,lo+4):
                    for row in (Path(task)/f'{mode}-{seed}.txt').read_text().splitlines():
                        assert int(row.split(',')[1])==seed
                        lines.append(f'{task},{mode},{row}\n')
        Path('raw.csv').write_text(''.join(lines))
    with open('raw.csv') as file: report(csv.reader(file))
    print(Path('summary.csv').read_text())

