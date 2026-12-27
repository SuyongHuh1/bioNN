import csv,statistics as st
from pathlib import Path
def read(p):
    return list(csv.reader(open(p)))
data=sum([read(p) for p in sorted(Path('.').glob('probe-*.csv'))],[])
old=read('../bioF7L18D/probe.csv')
assert all(tuple(r) in {tuple(x[:len(r)]) for x in data} for r in old)
for seed in range(89030,89034):
    rows=[r for r in data if int(r[1])==seed]
    print(seed)
    groups=[]
    for g in '01':
        tr=[r for r in rows if r[0]=='time' and r[2]==g]
        es=[r for r in rows if r[0]=='edge' and r[4]==g]
        assert len(tr)==int(es[0][5]) and len(es)==min(96,len(tr))
        assert all(int(x[8])==int(next(r[5] for r in tr if r[3]==x[6])) for x in es)
        groups.append([(int(r[6]),float(r[9]),float(r[10])) for r in es])
        print('time',g,len(tr),sum(int(r[5])>0 for r in tr),sum(int(r[6])>0 for r in tr))
    for positive in [False,True]:
        used=set();pairs=[]
        for delta,i,j in sorted((abs(i[1]-j[1]),i,j) for i in groups[0] for j in groups[1]):
            if delta>.02:break
            if positive and min(i[1],j[1])<=0:continue
            if used.intersection([i[0],j[0]]):continue
            used.update([i[0],j[0]])
            pairs.append((i[2],j[2]))
        print('positive' if positive else 'all',len(pairs),*[round(st.mean(r),6) for r in zip(*pairs)])
    ps=[r for r in rows if r[0]=='pair']
    print('pairs,zero,nonadditive at zero,order',len(ps),sum(r[4]=='0' for r in ps),sum(r[4]=='0' and r[5]!='0' for r in ps),sum(r[6]!=r[7] for r in ps))
if not Path('budget.csv').stat().st_size:quit()
a=read('budget.csv')
assert len(a)==52
for seed in range(89030,89034):
    block=[r for r in a if int(r[1])==seed]
    assert len({r[-1] for r in block})==1
    assert all(int(r[14])+int(r[15])==4096 for r in block)
for pg in ['0.001','0.003']:
    modes={}
    for k,u in [(0,0),(1,0),(3,0),(0,4),(1,4),(3,4),(0,-1)]:
        rows=[r for r in a if (r[5]=='1' if u==-1 else r[5]=='0' and r[2:5]==[pg,str(k),str(u)])]
        assert len(rows)==4
        modes[k,u]=[int(r[9]) for r in rows]
        print(pg,k,u,'W',[r[6] for r in rows],'correct',modes[k,u],'%',st.mean(modes[k,u])*100/32,'trials',st.mean(int(r[10]) for r in rows),'second',st.mean(int(r[15]) for r in rows))
    for u in [0,4]:
        diff=[(i-j)*100/32 for i,j in zip(modes[1,u],modes[3,u])]
        print('K minus shuffled',u,diff,st.mean(diff))
