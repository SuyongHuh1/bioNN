"""Post hoc: why are prospective changes so rarely expressed?"""
import glob,gzip,csv,math,collections
a=collections.Counter()
def record(k,d):
    a[k]+=1
    gaps[k].append(d)
gaps=collections.defaultdict(list)
examples=[]
for f in sorted(glob.glob('seeds-*.csv.gz')):
    for line in gzip.open(f,'rt'):
        k,*v=line.rstrip().split(',')
        if k=='B':seed,typ,rev,base=map(int,v)
        if k=='R':r=int(v[0]);order=v[-1]
        if k=='E':t=int(v[0])
        if k!='Q' or v[3]==v[4]:continue
        q,old,new,A,B,y,o,z=map(int,v[:8])
        pf,px,_,F,X=map(float,v[8:13])
        row=int(order[t+1]);label=(seed%2)^(row//2)^(row%2)
        gap=abs(F-X)
        record('all',gap)
        if (y>0)!=(z>0):record('decision_changed',gap)
        elif (y>0)==label:record('both_correct',gap)
        else:record('both_wrong',gap)
        if abs(pf-px)>1e-7 and F==X==0:record('probe_changed_but_zero',gap)
        if abs(F-X)>1e-7 and y==z:
            record('same_score_probability_changed',gap)
            examples.append((gap,seed,typ,rev,r,t+1,row,q,y,pf,px,F,X,int(v[14])/2**32))
for k,d in gaps.items():
    print(k,len(d),'sum_abs',sum(d),'maximum',max(d))
print('largest unchanged-score examples: gap seed type rev r zero_based_next_step row q score probeF probeX pF pX u')
for x in sorted(examples,reverse=True)[:3]:print(*x)
