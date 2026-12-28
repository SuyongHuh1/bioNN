import csv,sys,lzma,io
from pathlib import Path
import numpy as np
sys.path.insert(0,'../bioF7Org1')
from analyse import data,seeds,schedule,save,measures,fold
from scipy.sparse.csgraph import dijkstra
arms='OCDR'
def records(s):
    buf=io.BytesIO(lzma.decompress(Path(f'{s}.xz').read_bytes()))
    def read(*shape,dtype='<i4'):
        return np.frombuffer(buf.read(np.dtype(dtype).itemsize*int(np.prod(shape))),dtype).reshape(shape)
    for name in arms:
        c=read(512,19);rd=read(32);pr=read(16,4,3)
        x=read(32,16,32,dtype='u1')
        yield name,c,rd,pr,x,[(read(512,5,dtype='u1').astype('i4'),read(46,2),read(16)) for _ in range(32)]
    assert not buf.read()
def structure(s,name,c,rd,pr,orig):
    ref,rd0,pr0=orig
    assert np.array_equal(rd,rd0) and np.array_equal(pr,pr0)
    assert np.array_equal(c[:,:3],ref[:,:3])
    j=c[:,3::2];o=ref[:,3::2];delay=c[:,4::2]
    assert np.array_equal(delay,ref[:,4::2]) and np.array_equal(c[j,1],c[o,1])
    assert np.all(j!=np.arange(512)[:,None]) and np.all(np.diff(np.sort(j,axis=1),axis=1)>0)
    assert np.array_equal(np.sort(j.reshape(16,-1)),np.sort(o.reshape(16,-1)))
    assert np.array_equal(j[c[:,0]>=0],o[c[:,0]>=0])
    changed=(o!=j)
    ext=j//32!=np.arange(512)[:,None]//32
    assert np.all((ext!=(o//32!=np.arange(512)[:,None]//32))==changed)
    k=ext.sum(1)
    for i,r in enumerate(pr):
        assert len(set(r[:,0]))==4
        for u,a,b in r:
            assert u//32==i and a!=b and np.all(c[j[u,[a,b]],1]==1) and c[u,0]<0 and not changed[u].any()
    graph=np.zeros((512,512));graph[j,np.arange(512)[:,None]]=delay
    d=dijkstra(graph,indices=np.flatnonzero(c[:,0]>=0),min_only=True)
    assert np.all(np.isfinite(d[rd]))
    return dict(seed=s,arm=name,cross=k.sum(),Q=k@k,receivers=(k>0).sum(),changed=changed.sum(),reach=d[rd].mean(),
        length=np.minimum(abs(j-np.arange(512)[:,None]),512-abs(j-np.arange(512)[:,None])).mean())
def propagate(r,obs):
    for m,letter in enumerate('WX'):
        values=[];curve=np.zeros((46,2))
        for g,(v,t,sp) in enumerate(obs[m*16:m*16+16]):
            b=v[:,0]+256*v[:,1];h=v[:,2]+256*v[:,3];cnt=v[:,4]
            assert np.array_equal(t.sum(0),[b.sum(),h.sum()])
            assert sp[g]==b.sum() and sp.sum()==b.sum()+h.sum()
            assert max(cnt)<=32 and max(b)<=46*32 and max(h)<=46*480
            assert np.all((cnt==0)|(b+h>0))
            values.append([h.mean()*100/(46*480),b.mean()*100/(46*32),100*(cnt>0).mean(),100*(h==0).mean()])
            curve+=t
            regions.append(dict(seed=r['seed'],arm=r['arm'],mode=letter,g=g,H=values[-1][0],B=values[-1][1],read=values[-1][2],noExternal=values[-1][3]))
        H,B,R,U=np.mean(values,0)
        r.update({letter+k:q for k,q in zip(['H','B','ratio','read','noExternal'],[H,B,H/B if B else np.nan,R,U])})
        for tick,(b,h) in enumerate(curve):ticks.append(dict(seed=r['seed'],arm=r['arm'],mode=letter,t=tick,H=h*100/(16*512*480),B=b*100/(16*512*32)))
def behavior(s,x):
    X,y,seq=data(s);idx,hist=schedule(s,seq)
    assert np.array_equal(x[0]/8,X[:32,:,:32])
    z=np.ones((4,32,16,33));z[...,:32]=x/8
    p,j=np.indices((32,16))
    for f in (0,1):
        res=[]
        for u,target in enumerate([y[j],y[j^(p//2%2)]]):
            w=np.zeros((4,33,8))
            for t,b in enumerate(seq):
                a=z[:,hist[t,f+1],b,None,:]
                w+=.05*a.transpose(0,2,1)*(target[hist[t,f+1],b]-a@w)/np.maximum(1,(a*a).sum(-1,keepdims=True)/8)
            v=(z.reshape(4,512,33)@w).reshape(4,32,16,8)
            mask=np.where(np.ptp(v,axis=-1)>0,(1<<np.argsort(-v,axis=-1,kind='stable')[...,:4]).sum(-1),0)
            pred.append(mask.astype('u1').tobytes())
            assert np.array_equal(mask[0],prior[s-89030,f,u,0])
            res.append(mask==(target@(1<<np.arange(8))))
        for i,a in enumerate(arms):
            good=res[0][i,fold[1-f]]
            folds.append(dict(seed=s,arm=a,fold=f,novel=100*good.mean(),history=100*res[1][i,fold[1-f]].mean(),
                 four=100*good.reshape(-1,4).all(1).mean(),rate=100*z[i,fold[1-f],:,:32].mean(),**measures(z[i,:,:,:32],f)))
if __name__=='__main__':
    regions=[];ticks=[];pred=[];folds=[];summary=[];decisions=[]
    prior=np.frombuffer(lzma.decompress(Path('../bioF7Org1/output.xz').read_bytes()),'u1').reshape(4,2,2,6,32,16)
    for s in seeds:
        models={};features=[];nums=[]
        for a,c,rd,pr,x,obs in records(s):
            if a=='O':orig=c,rd,pr
            else:nums.append((c[:,3::2]!=orig[0][:,3::2]).reshape(16,-1).sum(1))
            r=structure(s,a,c,rd,pr,orig)
            propagate(r,obs);features.append(x);models[a]=r
        assert np.all(np.array(nums)==nums[0])
        behavior(s,np.array(features))
        for a,r in models.items():
            group=[u for u in folds if u['arm']==a and u['seed']==s]
            r.update({k:np.mean([u[k] for u in group]) for k in list(group[0])[3:]})
            summary.append(r)
        O,C,D,R=models.values()
        assert C['Q']>O['Q']>D['Q']
        d=dict(seed=s)
        for m in 'WX':
            d[m+'reduction']=100*(1-C[m+'H']/D[m+'H'])
            d[m+'belowR']=int(C[m+'H']<R[m+'H'])
            d[m+'Bfrac']=C[m+'B']/D[m+'B']
        safe=all(C[k]<=D[k]+6.25 for k in ['first','last']) and all(C[k]>=D[k]-6.25 for k in ['novel','history'])
        d['safe']=int(safe);d['passed']=int(safe and all(d[m+'reduction']>=10 and d[m+'belowR'] and d[m+'Bfrac']>=.9 for m in 'WX'))
        decisions.append(d)
    for n,rs in [('regions',regions),('time',ticks),('folds',folds),('seeds',summary),('decision',decisions)]:save(n,rs)
    Path('output.xz').write_bytes(lzma.compress(b''.join(pred)))
    print('metric O C D R')
    for k in list(summary[0])[2:]:print(k,*[round(np.mean([r[k] for r in summary if r['arm']==a]),6) for a in arms])
    print('pass',sum(d['passed'] for d in decisions))
