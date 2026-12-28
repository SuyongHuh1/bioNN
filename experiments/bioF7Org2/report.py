import csv,sys,lzma
from pathlib import Path
import numpy as np
sys.path.insert(0,'../bioF7Org1')
from analyse import data,seeds,schedule,save,measures,fold
arms='FDTGPKS'
def unpack():
    raw=lzma.decompress(Path('raw.xz').read_bytes())
    size=512*14*4+7*512*32
    assert len(raw)==16*size
    for off in range(0,len(raw),size):
        c=np.frombuffer(raw,'<i4',512*14,off).reshape(512,14)
        t=np.frombuffer(raw,'u1',7*512*32,off+512*14*4).reshape(7,32,16,32)
        yield c,t
def main():
    prior=lzma.decompress(Path('../bioF7Org1/raw.xz').read_bytes())
    raw=unpack();pred=[];rows=[];stats=[];pair=[];means=[]
    p,j=np.indices((32,16))
    for si,s in enumerate(seeds):
        _,y,seq=data(s);idx,hist=schedule(s,seq)
        for f in range(2):
            for l in range(2):
                c,t=next(raw)
                off=(4*si+2*f+l)*201856
                assert np.array_equal(c[:,:4],np.frombuffer(prior,'<i4',512*40,off).reshape(512,40)[:,-4:])
                assert np.array_equal(t[:2],np.frombuffer(prior,'u1',3*512*78,off+82048).reshape(3,32,16,78)[:2,:,:,:32])
                use=c[:,7:].astype(bool)
                J,U,L=c[:,4:7].T
                F,D,T,G,P,K,S=use.T
                assert not F.any() and np.array_equal(D,c[:,0]>=0) and np.all(T<=D)
                assert np.array_equal(G,(J>U+L)&D) and np.array_equal(P,T&G) and np.array_equal(S,P)
                assert K.sum()==P.sum() and np.all(K<=D)
                x=np.ones((7,32,16,33));x[...,:32]=t/8
                scores=[]
                for target in [y[j],y[j^((p//2)%2)]]:
                    W=np.zeros((7,33,8))
                    for step,b in enumerate(seq):
                        prev=hist[step,f+1];z=x[:,prev,b,None,:]
                        W+=.05*z.transpose(0,2,1)*(target[prev,b]-z@W)/np.maximum(1,(z*z).sum(-1,keepdims=True)/8)
                    v=(x.reshape(7,512,33)@W).reshape(7,32,16,8)
                    top=np.argsort(-v,axis=-1,kind='stable')[...,:4]
                    out=np.where(np.ptp(v,axis=-1)>0,(1<<top).sum(-1),0)
                    pred.append(out.astype('u1').tobytes())
                    gap=np.where(target==1,v,np.inf).min(-1)-np.where(target==0,v,-np.inf).max(-1)
                    scores.append((out==target@(1<<np.arange(8)),gap))
                for i,a in enumerate(arms):
                    tr=fold[f];te=fold[1-f];good,gap=scores[0];m=use[:,i]
                    rows.append(dict(seed=s,fold=f,layout=l,arm=a,receivers=m.sum(),seen=100*good[i,tr].mean(),
                        novel=100*good[i,te].mean(),four=100*good[i,te].reshape(-1,4).all(1).mean(),
                        margin=gap[i,te].mean(),history=100*scores[1][0][i,te].mean(),rate=t[i,te].mean()/8,
                        **measures(x[i,:,:,:32],f)))
                    if a!='S':
                        stats.append(dict(seed=s,fold=f,layout=l,arm=a,J=J[m].sum(),U=U[m].sum(),L=L[m].sum()))
        for l in range(2):
            d={}
            for a in arms:
                g=[r for r in rows if r['seed']==s and r['layout']==l and r['arm']==a]
                d[a]={k:np.mean([r[k] for r in g]) for k in list(g[0])[4:]}
                means.append(dict(seed=s,layout=l,arm=a,**d[a]))
            n={k:r['novel'] for k,r in d.items()}
            rule=[n['P']-n['F']>=6.25,n['P']>n['K'],n['P']>n['S'],d['P']['Cdot']>d['F']['Cdot'],
                  d['P']['four']>=d['F']['four'],d['P']['history']>=d['F']['history']-6.25]
            pair.append(dict(seed=s,layout=l,PF=n['P']-n['F'],PK=n['P']-n['K'],PS=n['P']-n['S'],
                TD=n['T']-n['D'],PG=n['P']-n['G'],flags=''.join(str(int(i)) for i in rule),
                passed=int(all(rule)),sparse=int(n['T']>n['D'] and n['P']>n['G'])))
    Path('output.xz').write_bytes(lzma.compress(b''.join(pred)))
    for name,r in [('folds',rows),('counts',stats),('seeds',means),('decision',pair)]:save(name,r)
    for l in range(2):
        print('layout',l,*list(means[0])[3:])
        for a in arms:
            g=[r for r in means if r['layout']==l and r['arm']==a]
            print(a,*[round(np.mean([r[k] for r in g]),7) for k in list(g[0])[3:]])
        for k in ['passed','sparse']:print(k,sum(r[k] for r in pair if r['layout']==l))
if __name__=='__main__':main()
