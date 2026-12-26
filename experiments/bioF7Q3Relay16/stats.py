import statistics as st, csv
from pathlib import Path
def read(f):return list(csv.reader(Path(f).read_text().splitlines()))
def ci(a):
    m=st.mean(a);h=4.5*st.stdev(a)/len(a)**.5
    return f'{m:.3f} [{m-h:.3f},{m+h:.3f}]'
d=read('dual.csv');assert len(d)==896
print('arm mode part | B Y both silentB % | joint interval')
for arm,mode in [('one',0),('mix',0),('mix',1),('mix',2),('mix',3),('first',0),('add',0)]:
    for label,k,v in [('all',0,'')]+([('short',5,'7'),('long',5,'21')] if arm=='mix' and mode==0 else [])+([('old',4,'0'),('second',4,'1')] if arm in ['first','add'] else []):
        rows=[r for r in d if r[1]==arm and r[2]==str(mode) and (not k or r[k]==v)]
        values=[]
        for i in range(493000,493016):
            subset=[r for r in rows if r[0]==str(i)]
            values.append([100*st.mean(int(r[j]) for r in subset)/12 for j in range(9,13)])
        print(arm,mode,label,*[round(st.mean(z),2) for z in zip(*values)],ci([x[2] for x in values]))
if Path('trace.csv').exists():
    t={(int(i),int(g),int(r),int(b)):list(map(float,v)) for i,g,r,b,*v in read('trace.csv')}
    assert len(t)==144
    for stage,n in [(0,3600),(5,40),(40,280)]:
        print('stage',stage,'summed gain per episode x1000, slow minus mid')
        def series(g,j):
            return [(t[i,g,stage,2][j]-t[i,g,stage,1][j])*1000/n for i in range(492000,492008)]
        prev=[0]*8
        for j in range(4):
            a=series(14,j);b=series(9,j);diff=[y-x for x,y in zip(a,b)]
            print(j,round(st.mean(a),3),round(st.mean(b),3),'delta',ci(diff),'increment',ci([y-x for x,y in zip(prev,diff)]));prev=diff
        for g in [14,9]:
            print(g,'B spike counts per episode',*[round(st.mean(t[i,g,stage,0][j]/n for i in range(492000,492008)),3) for j in range(4,8)])
