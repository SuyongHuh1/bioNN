from report import *
import csv
def verify():
    raw=unpack();diagnostics=[]
    output=np.frombuffer(lzma.decompress(Path('output.xz').read_bytes()),'u1').reshape(4,2,2,2,7,32,16)
    base=np.frombuffer(lzma.decompress(Path('../bioF7Org1/output.xz').read_bytes()),'u1').reshape(4,2,2,6,32,16)
    n=0
    for si,s in enumerate(seeds):
        _,y,seq=data(s);idx,h=schedule(s,seq)
        for f in range(2):
            for l in range(2):
                c,t=next(raw)
                pred=output[si,f,l]
                assert np.array_equal(pred[:,:2],base[si,f,:,3*l:3*l+2])
                test=fold[1-f]
                for m,a in enumerate(arms):
                    r=t[m]
                    x=np.concatenate([r/8,np.ones((32,16,1))],axis=-1)
                    if not c[:,7+m].any():
                        assert np.array_equal(r,t[0]) and np.array_equal(pred[:,m],pred[:,0])
                    for b in range(2):
                        W=np.zeros((33,8))
                        for j,p in zip(seq,h[:,f+1]):
                            u=x[p,j]
                            W+=.05*np.outer(u,y[j^(b*(p//2%2))]-u@W)/max(1,u@u/8)
                        v=x@W
                        out=np.where(np.ptp(v,axis=2)>0,(2**np.argsort(-v,axis=2,kind='stable')[:,:,:4]).sum(-1),0)
                        assert np.array_equal(out,pred[b,m]);n+=out.size
                    diff=(r[test]!=t[0,test])
                    labels=y@(1<<np.arange(8))
                    old=pred[0,0,test]==labels
                    now=pred[0,m,test]==labels
                    diagnostics.append(dict(seed=s,fold=f,layout=l,arm=a,receivers=sum(c[:,7+m]),
                         vectorChanged=100*diff.any(-1).mean(),cellChanged=100*diff.mean(),
                         outputChanged=100*(pred[0,m,test]!=pred[0,0,test]).mean(),
                         gained=int((~old&now).sum()),lost=int((old&~now).sum())))
    save('diagnostics',diagnostics)
    print('verified predictions',n)
    for l in (0,1):
        print('layout',l,'receivers vectorChanged cellChanged outputChanged gained lost')
        for a in arms:
            g=[r for r in diagnostics if r['layout']==l and r['arm']==a]
            print(a,*[round(np.mean([r[k] for r in g]),5) for k in list(g[0])[4:]])
if __name__=='__main__':verify()
