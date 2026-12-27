import sys, lzma, csv
from pathlib import Path
import numpy as np
from scipy.sparse.csgraph import dijkstra
sys.path.insert(0,'../bioF7L18N')
from learn import data,fold,seeds,schedule
def save(n,r):
    with open(n+'.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=r[0],lineterminator='\n')
        w.writeheader();w.writerows(r)
def unpack():
    b=lzma.decompress(Path('raw.xz').read_bytes())
    assert len(b)==16*201856
    for off in range(0,len(b),201856):
        cells=np.frombuffer(b,'<i4',512*40,off).reshape(512,40)
        rd=np.frombuffer(b,'<i4',32,off+81920)
        tr=np.frombuffer(b,'u1',3*512*78,off+82048).reshape(3,32,16,78)
        yield cells,rd,tr
def audit(c,rd,l):
    e=c[:,4:36].reshape(-1,8,4);j,old,new,v=e.transpose(2,0,1)
    exc=c[j,1]>0
    assert np.all(np.sort(old,1)==np.sort(new,1)) and np.all(old[~exc]==new[~exc])
    assert not l and np.array_equal(old,new) or l
    move=c[:,-4:];cnt=0;both=0
    for i,m in enumerate(move):
        opts=np.where(exc[i])[0]
        if len(opts):
            u=opts[v[i,opts].argmax()];d=opts[v[i,opts].argmin()]
            if v[i,u]>0 and v[i,u]>v[i,d]:
                assert tuple(m[:2])==(u,d) and m[2]!=m[3] and all(k in opts for k in m)
                assert c[i,0]<0
                cnt+=1;both+=int(np.array_equal(m[:2],m[2:]))
                continue
        assert np.all(m==-1)
    graph=np.zeros((512,512));graph[j,np.arange(512)[:,None]]=new
    dist=dijkstra(graph,indices=np.flatnonzero(c[:,0]>=0),min_only=True)
    return dict(changedDelay=int((old!=new).sum()),minPath=dist[rd].mean(),receivers=cnt,writes=2*cnt,sameMove=both)
def measures(x,f):
    # x indexed by history, current item and read cell
    t=x.reshape(32,4,4,32)
    C=t[:,:,0]-t[:,:,1]-t[:,:,2]+t[:,:,3]
    g=C[fold[f]].mean(0)*C[fold[1-f]].mean(0)
    h=t[fold[1-f]]
    return dict(Cdot=g.mean(),Cpower=(C[fold[1-f]]**2).mean(),
      first=100*np.all(h==h[:,:,np.arange(4)^2],-1).mean(),
      last=100*np.all(h==h[:,:,np.arange(4)^1],-1).mean())
def main():
    ref=np.frombuffer(lzma.decompress(Path('../bioF7L18N/pred.xz').read_bytes()),'u1').reshape(4,7,35,34,16)
    records=[];logs=[];pred=[];raw=unpack()
    p,j=np.indices((32,16))
    for si,s in enumerate(seeds):
        X,y,seq=data(s);idx,hist=schedule(s,seq)
        for f in range(2):
            xs=[]
            for l in range(2):
                c,rd,tr=next(raw)
                if not f and not l:c0=c;rd0=rd
                assert np.array_equal(rd,rd0) and np.array_equal(c[:,:4],c0[:,:4])
                assert np.array_equal(c[:,4:36].reshape(512,8,4)[:,:,:2],c0[:,4:36].reshape(512,8,4)[:,:,:2])
                logs.append(dict(seed=s,fold=f,layout=l,**audit(c,rd,l)))
                if not l:assert np.array_equal(tr[0,:,:,:32]/8,X[:32,:,:32])
                if not f:
                    if not l:base=[]
                    base.append(tr[0])
                assert np.array_equal(tr[0],base[l])
                assert np.array_equal(tr[...,:32].sum(-1),tr[...,-8:].sum(-1))
                xs.extend(tr)
            arr=np.array(xs)
            x=np.ones((6,32,16,33));x[...,:32]=arr[...,:32]/8
            scores=[]
            for target in [y[j],y[j^((p//2)%2)]]:
                W=np.zeros((6,33,8))
                for t,b in enumerate(seq):
                    prev=hist[t,f+1];z=x[:,prev,b,None,:]
                    W+=.05*z.transpose(0,2,1)*(target[prev,b]-z@W)/np.maximum(1,(z*z).sum(-1,keepdims=True)/8)
                v=(x.reshape(6,512,33)@W).reshape(6,32,16,8)
                top=np.argsort(-v,axis=-1,kind='stable')[...,:4]
                out=np.where(np.ptp(v,axis=-1)>0,(1<<top).sum(-1),0)
                if not scores:assert np.array_equal(out[0],ref[si,-1,f+1,:32])
                pred.append(out.astype('u1').tobytes())
                ok=out==(target@(1<<np.arange(8)))
                gap=np.where(target==1,v,np.inf).min(-1)-np.where(target==0,v,-np.inf).max(-1)
                scores.append((ok,gap))
            for i,a in enumerate(['00','0L','0S','10','1L','1S']):
                train=fold[f];test=fold[1-f]
                good,gap=scores[0]
                act=arr[i,test,:,32:]
                records.append(dict(seed=s,fold=f,arm=a,seen=100*good[i,train].mean(),novel=100*good[i,test].mean(),
                   four=100*good[i,test].reshape(-1,4).all(1).mean(),margin=gap[i,test].mean(),
                   history=100*scores[1][0][i,test].mean(),activity=act.mean()/32,readRate=act[...,-8:].mean()/32,
                   **measures(x[i,:,:,:32],f)))
    Path('output.xz').write_bytes(lzma.compress(b''.join(pred)))
    save('folds',records);save('structure',logs)
    means=[];dec=[]
    for s in seeds:
        d={}
        for a in ['00','0L','0S','10','1L','1S']:
            group=[r for r in records if r['seed']==s and r['arm']==a]
            d[a]=dict(seed=s,arm=a,**{k:np.mean([r[k] for r in group]) for k in list(group[0])[3:]})
            means.append(d[a])
        P={a:r['novel'] for a,r in d.items()}
        I=P['1L']-P['10']-P['0L']+P['00']
        D=d['1L'];A=d['00']
        rule=[P['1L']-P['00']>=6.25,P['1L']>P['10'],P['1L']>P['1S'],I>0,D['Cdot']>A['Cdot'],D['four']>=A['four'],D['history']>=A['history']-6.25]
        dec.append(dict(seed=s,gain=P['1L']-P['00'],interaction=I,flags=''.join(str(int(k)) for k in rule),passed=int(all(rule))))
    save('seeds',means);save('decision',dec)
    for rows,k in [(means,'arm'),(logs,'layout')]:
        print(*list(rows[0])[2 if k=='arm' else 3:])
        for a in dict.fromkeys(r[k] for r in rows):
            print(a,*[round(np.mean([r[q] for r in rows if r[k]==a]),7) for q in list(rows[0])[2 if k=='arm' else 3:]])
    for v in dec:print(*v.values())
if __name__=='__main__':main()
