import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
import csv,numpy as np
from pathlib import Path
ref=Path('../bioF7Q3Relay12')
check={(int(x['seed']),int(x['id'])):list(map(int,[x['correct'],x['wrong']])) for x in csv.DictReader((ref/'conflict489.csv').open())}
baseline={(int(x['seed']),x['group'],int(x['r'])):x for x in csv.DictReader((ref/'seeds489.csv').open())}
def stats(x):
    x=np.array(x);m=x.mean();h=4.5*x.std(ddof=1)/np.sqrt(len(x))
    return f'{m:.4f} [{m-h:.4f},{m+h:.4f}]'
def save(path,rows):
    with open(path,'w') as f:
        w=csv.DictWriter(f,fieldnames=rows[-1].keys());w.writeheader()
        for row in rows:w.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in row.items()})
def geometry(x,center=True):
    if center:x=x-x.mean(0)
    U,s,V=np.linalg.svd(x,full_matrices=False)
    assert s[3]>1e-10
    p=(s/s.dot(s)**.5)**2
    return np.exp(-p@np.log(p+1e-300)),V[:4]
def overlap(a,b):return ((a@b.T)**2).sum()/4
def cos(a,b):return np.sum(a*b)/np.sqrt(np.sum(a*a)*np.sum(b*b))
def seed(i):
    raw=list(csv.reader(Path(f'{i}.txt').read_text().splitlines()))
    assert len(raw)==256
    out=[];details=[]
    with open(f'{i}.bin','rb') as f:
        W=np.fromfile(f,'f4',2*192*96).reshape(2,192,96).astype(float)
        delay=np.fromfile(f,'u1',192*96).reshape(192,96).astype(int)-1
        X=np.fromfile(f,'u1').reshape(128,2,5,192).astype(float)
    assert delay.min()==0 and delay.max()==25
    w0,w1=W
    a=dict(seed=i,cosW=cos(w0,w1),cosRow=np.mean([cos(u,v) for u,v in zip(w0,w1)]),normRatio=np.linalg.norm(w1)/np.linalg.norm(w0))
    signed=W[:,:,:48].mean(2)-W[:,:,48:].mean(2)
    a['cosSigned']=cos(*signed)
    a['cosSignedDelay']=cos(*[np.array([((w[:,:48]*(delay[:,:48]==d)).sum(1)-(w[:,48:]*(delay[:,48:]==d)).sum(1)) for d in range(26)]) for w in W])
    bases={}
    for j,r in enumerate([5,40]):
        w=W[j]
        a['rankW'+str(r)]=geometry(w,False)[0]
        a['rankD'+str(r)]=geometry(np.hstack([w*(delay==d) for d in range(26)]),False)[0]
        for tag,Z in [('cell',X[:,j].sum(1)),('time',X[:,j].reshape(128,-1))]:
            K=Z[:64].reshape(4,16,-1).mean(0)
            H=Z[64:].reshape(8,8,-1).mean(0)
            for t,z in [('K',K),('H',H),('all',np.vstack([K,H]))]:
                a[tag+t+str(r)],bases[tag,t,r]=geometry(z)
            a[tag+'KH'+str(r)]=overlap(bases[tag,'K',r],bases[tag,'H',r])
        for g in ['diff','same','H']:
            ix=[k for k,x in enumerate(raw[j::2]) if x[0]==g]
            if not ix:continue
            sub=[raw[2*k+j] for k in ix]
            assert all(int(x[2])==r for x in sub)
            z=np.array([list(map(int,x[5:])) for x in sub]).reshape(len(ix),-1,2)
            if i<490000:
                prev=baseline[i,g,r]
                assert int(prev['n'])==len(ix)
                for field,arr in zip(['hit','wrong','silent'],[z[:,0,0]>z[:,0,1],z[:,0,0]<z[:,0,1],z[:,0].sum(1)==0]):
                    assert abs(arr.mean()*100-float(prev[field]))<1e-6
                if g=='diff' and r==40:
                    for x,t in zip(sub,z):assert check[i,int(x[1])]==t[0].tolist()
            hit=100.*(z[:,:,0]>z[:,:,1])
            row=dict(seed=i,group=g,r=r,n=len(ix),hit=hit[:,0].mean())
            for l,t in enumerate(['I','T','IT']):
                m=hit[:,1+l:13:3]
                row[t]=m.mean()
                row[t+'loss']=np.mean((hit[:,0,None]>0)&(m==0))*100
                row[t+'fix']=np.mean((hit[:,0,None]==0)&(m>0))*100
            if r==40:
                for l,t in enumerate(['past','oldW','both']):row[t]=hit[:,13+l].mean()
            out.append(row)
            if g=='diff':
                for k,x,h in zip(ix,sub,hit):
                    b=int(x[3])-8;sp=X[k,j,:,48*b:48*b+48]
                    details.append([i,x[1],r,int(sp.sum()),int(h[0]>0),*[int(sum(h[1+l:13:3])/100) for l in range(3)],*[int(v>0) for v in h[13:]]])
    for tag in ['cell','time']:
        for t in ['K','H']:a[tag+t+'Across']=overlap(bases[tag,t,5],bases[tag,t,40])
    return out,a,details
def report(block):
    out=[];geo=[];detail=[]
    for i in range(block*1000,block*1000+16):
        o,a,d=seed(i);out.extend(o);geo.append(a);detail.extend(d)
    save(f'scores{block}.csv',out);save(f'geometry{block}.csv',geo)
    with open(f'trials{block}.csv','w') as f:
        w=csv.writer(f);w.writerow('seed id r spikes hit I4 T4 IT4 past oldW both'.split());w.writerows([x+['']*(11-len(x)) for x in detail])
    print(block,'seed-group checks' if block==489 else 'seed-groups',len(out),'diff trials at 40',len(detail)//2)
    for g in ['diff','same','H']:
        def v(t,r):return np.array([x[t] for x in out if x['group']==g and x['r']==r])
        for r in [5,40]:
            h=v('hit',r)
            print(g,r,'nseeds',len(h),'hit',round(h.mean(),4))
            for t in ['I','T','IT']+(['past','oldW','both'] if r==40 else []):
                d=v(t,r)
                print(t,round(d.mean(),4),'control-minus-swap' if t in ['I','T','IT'] else 'restore-minus-control',stats(h-d if t in ['I','T','IT'] else d-h))
        for t in ['I','T','IT']:
            print(t,'change of swap loss',stats(v('hit',40)-v(t,40)-v('hit',5)+v(t,5)))
    def val(t):return np.array([x[t] for x in geo])
    for k in geo[0]:
        if k=='seed':continue
        if k.endswith('5'):
            z=k[:-1]+'40'
            print(k,round(val(k).mean(),4),'to',round(val(z).mean(),4),'ratio',stats(val(z)/val(k)),'delta',stats(val(z)-val(k)))
        elif not k.endswith('40'):print(k,stats(val(k)))
if __name__=='__main__':
    for block in [489,490]:report(block)
