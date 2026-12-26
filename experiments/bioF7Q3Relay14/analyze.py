import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
import csv,numpy as np
from pathlib import Path
def read(p):return csv.DictReader(Path(p).read_text().splitlines())
ref=Path('../bioF7Q3Relay13')
score={(int(x['seed']),x['group'],int(x['r'])):float(x['hit']) for x in read(ref/'scores490.csv')}
hits={(int(x['seed']),int(x['id']),int(x['r'])):int(x['hit']) for x in read(ref/'trials490.csv')}
def ci(a):
    a=np.asarray(a);m=a.mean();h=4.5*a.std(ddof=1)/len(a)**.5
    return f'{m:.3f} [{m-h:.3f},{m+h:.3f}]'
def show(v):return ' '.join('%.3f'%x for x in v)
def save(p,rows):
    with open(p,'w') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader()
        for x in rows:wr.writerow({k:round(v,7) if isinstance(v,float) else v for k,v in x.items()})
def summary(i):
    data={}; output=[];time=[];jac=[];matches=0;ids=[]
    for g,k,a,*y in csv.reader(Path(str(i)+'.txt').read_text().splitlines()):
        data.setdefault(g,{}).setdefault(a,[]).append(list(map(int,y)))
        if g=='diff' and a=='early':ids.append(int(k))
    assert sum(len(x['early']) for x in data.values())==128
    for g,x in data.items():
        z={a:np.array(y).reshape(-1,2,10) for a,y in x.items()}
        margin={a:v[:,0]-v[:,1] for a,v in z.items()}
        hit={a:100.*(v.sum(1)>0) for a,v in margin.items()}
        if i<491000:
            for r,a in [(5,'early'),(40,'late')]:
                assert abs(score[i,g,r]-hit[a].mean())<1e-6,(i,g,r,hit[a].mean(),score[i,g,r])
                if g=='diff':
                    for k,h in zip(ids,hit[a]):assert h==100*hits[i,k,r],(i,k,r)
                    matches+=len(ids)
        for a,v in z.items():
            c,w=v.sum(2).T
            output.append(dict(seed=i,group=g,arm=a,n=len(c),hit=hit[a].mean(),wrong=100*(w>c).mean(),silent=100*(c+w==0).mean(),gap=(c-w).mean(),fix=100*((c>w)&(hit['late']==0)).mean(),lost=100*((c<=w)&(hit['late']>0)).mean()))
        if g=='H':continue
        for a in ['late','P','B','none','early','state','weight','buf','lagB','lagP']:
            time.append(dict(seed=i,group=g,arm=a,**{'t'+str(26+t):m for t,m in enumerate(margin[a].mean(0))}))
        for tag,arms in [('paths',['late','P','B','none']),('buffers',['toBY','toB','toY','late']),('state_w',['early','state','weight','late'])]:
            def mixed(x):
                a,b,c,d=[x[v] for v in arms];return a-b-c+d
            m=mixed(margin)
            time.append(dict(seed=i,group=g,arm=tag,**{'t'+str(26+t):v for t,v in enumerate(m.mean(0))}))
            output.append(dict(seed=i,group=g,arm=tag,n=len(m),hit=mixed(hit).mean(),wrong='',silent='',gap=m.sum(1).mean(),fix=100*(m!=0).any(1).mean(),lost=abs(m).sum(1).mean()))
    a=np.fromfile(f'{i}.bin','i2').reshape(len(ids),2,2,10,2,2,10).astype(float)
    y=a[...,0,:]-a[...,1,:]
    for ir,r in enumerate([5,40]):
        for ih,h in enumerate([.02,.01]):
            J=((y[:,ir,ih,:,0]-y[:,ir,ih,:,1])/(2*h)).transpose(0,2,1)
            S=np.linalg.svd(J,compute_uv=False)
            E=(S*S).sum(1);p=S*S/np.maximum(E[:,None],1e-30)
            rank=np.where(E>0,np.exp(-(p*np.log(p+1e-300)).sum(1)),0)
            def rms(M):return np.sqrt(np.mean(M*M))
            jac.append(dict(seed=i,r=r,h=h,nonzero=100*(E>0).mean(),sigma=S[:,0].mean(),rank=rank.mean(),rankActive=rank[E>0].mean() if (E>0).any() else 0,P=rms(J[:,:,:5]),B=rms(J[:,:,5:]),**{'in'+str(t+21):rms(J[:,:,[t,t+5]]) for t in range(5)},**{'out'+str(t+26):rms(J[:,t]) for t in range(10)}))
    return output,time,jac,matches
def run(block):
    rows=[];tm=[];jac=[];n=0
    for i in range(1000*block,1000*block+16):
        d,t,j,m=summary(i);rows+=d;tm+=t;jac+=j;n+=m
    print(block,'diff hits verified',n)
    save(f'states{block}.csv',rows);save(f'time{block}.csv',tm);save(f'sensitivity{block}.csv',jac)
    for group in ['diff','same','H']:
        def v(a,k='hit'):return np.array([x[k] for x in rows if x['arm']==a and x['group']==group])
        print(group,'hit | vs late | signed gap')
        for a in dict.fromkeys(x['arm'] for x in rows if x['group']==group):
            if a in ['paths','buffers','state_w']:
                print(a,'mixed hit',ci(v(a)),'gap',ci(v(a,'gap')),'any% L1',show([v(a,k).mean() for k in ['fix','lost']]))
            else:print(a,'%.3f'%v(a).mean(),ci(v(a)-v('late')),round(v(a,'gap').mean(),3))
    print('diff time 26..35')
    for a in dict.fromkeys(x['arm'] for x in tm):
        print(a,show([np.mean([x['t'+str(t)] for x in tm if x['arm']==a and x['group']=='diff']) for t in range(26,36)]))
    print('Jac',*list(jac[0])[3:])
    for h in [.02,.01]:
        def j(r,k):return np.array([x[k] for x in jac if x['r']==r and x['h']==h])
        for r in [5,40]:print(h,r,show([j(r,k).mean() for k in list(jac[0])[3:]]))
        print('40-5',*[k+' '+ci(j(40,k)-j(5,k)) for k in ['sigma','rank','P','B']])
if __name__=='__main__':
    for b in (490,491):run(b)
