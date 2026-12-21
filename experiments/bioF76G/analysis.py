import csv,glob,gzip,collections
import numpy as np
stream=[]
diagnosis=[]
cases=[]
ids=set()
names="J K P_end B_end P_all K_all edits".split()
def keep(m):return (base&15&~m)==0
def gain(m):return (m>>4).bit_count()>(base>>4).bit_count()
def metrics(a):
    q,init,num,*path=a
    assert len(path)==16
    m=path[-1]
    p=all(keep(x) for x in [init]+path)
    return np.array([m.bit_count()/8,keep(m) and gain(m),keep(m),gain(m),p,p and gain(m),num],float)
def read(it,mode):
    kind,*z=next(it)
    assert kind==mode
    return list(map(int,z))
for f in sorted(glob.glob('seeds-*.csv.gz')):
    with gzip.open(f,'rt') as h:
        it=csv.reader(h)
        for k,*a in it:
            assert k=='H'
            seed,typ,rev,base=map(int,a)
            seen=set()
            for r in range(4):
                key=(seed,typ,rev,r)
                ids.add(key)
                row=next(it)
                assert row[:2]==['R',str(r)] and len(row[3])==32
                assert row[3][:16] not in seen
                seen.add(row[3][:16])
                assert all(sorted(row[3][i:i+4])==list('0123') for i in range(0,32,4))
                F,W,U=[read(it,m) for m in 'FWU']
                assert all(x[:2]==[-1,base] for x in [F,W,U])
                stream.append((seed,np.stack(list(map(metrics,[W,U,F])))))
                p=F[3:]
                L=next((i for i,m in enumerate(p) if not keep(m)),16)
                G=next((i for i,m in enumerate(p) if gain(m)),16)
                if L!=G or L==16:continue
                t,*ed=read(it,'E')
                assert t==L and ed and sorted(set(ed))==ed
                ref=read(it,'D')
                assert ref[0]==-1 and ref[1]==p[t] and ref[3:18-t]==p[t+1:]
                allv=[];safe=[]
                for q in ed:
                    v=read(it,'D')
                    assert v[0]==q
                    allv.append(metrics(v))
                    if keep(v[1]) and gain(v[1]):safe.append(allv[-1])
                cases.append([*key,t+1,len(ed),len(safe)])
                if safe:
                    diagnosis.append((seed,np.stack([np.mean(safe,0),np.mean(allv,0),metrics(ref)])))
assert len(ids)==len(stream)==3072
with open('cases.csv','x') as f:
    w=csv.writer(f);w.writerow('seed type rev r step proposals safe'.split());w.writerows(cases)
print('both',len(cases),'safe',len(diagnosis),'all_safe',sum(x[-1]==x[-2] for x in cases))
for label,data in [('DRF',diagnosis),('WUF',stream)]:
    by=collections.defaultdict(list)
    for s,m in data:by[s].append(m)
    print(label,'seeds',len(by),'trials',len(data))
    if len(by)<2:continue
    z=np.stack([np.mean(x,0) for x in by.values()])
    print('metric',*label,'delta1 lo1 hi1 delta2 lo2 hi2')
    for i,name in enumerate(names):
        out=list(z[:,:,i].mean(0))
        for j in [1,2]:
            d=z[:,0,i]-z[:,j,i]
            h=3.2*d.std(ddof=1)/np.sqrt(len(d))
            out.extend([d.mean(),d.mean()-h,d.mean()+h])
        print(name,*('%.7f'%x for x in out))
