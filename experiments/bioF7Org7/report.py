import csv,lzma,sys
import numpy as np
from pathlib import Path
sys.path.insert(0,'../bioF7L18N')
from learn import data,seeds,fold,schedule
def save(name,g):
    with open(name+'.csv','w') as out:
        w=csv.DictWriter(out,fieldnames=g[0],lineterminator='\n')
        w.writeheader();w.writerows(g)
def contrast(a):
    return a[:,:,0]-a[:,:,1]-a[:,:,2]+a[:,:,3]
def measure(C):
    u,v=C[fold].mean(1)
    a,b=u.mean(0),v.mean(0)
    power=(C*C).mean()
    dot=(u*v).mean()
    shared=(a*b).mean()
    specific=((u-a)*(v-b)).mean()
    assert np.isclose(dot,shared+specific)
    div=lambda x:x/power if power else np.nan
    return dict(Q=div(dot),common=div(shared),specific=div(specific),power=power,dot=dot)
def spectrum(x):
    return ' '.join('%.10g'%z for z in np.linalg.svd(x,compute_uv=False))
def transfer(C,Y):
    u,v=C[fold].mean(1)
    def loss(a,b):
        return np.linalg.norm(b@np.linalg.pinv(a)@Y-Y)**2/np.linalg.norm(Y)**2
    return dict(rankY=np.linalg.matrix_rank(Y),rankU=np.linalg.matrix_rank(u),rankV=np.linalg.matrix_rank(v),
        svY=spectrum(Y),svU=spectrum(u),svV=spectrum(v),inside=(loss(u,u)+loss(v,v))/2,
        error=(loss(u,v)+loss(v,u))/2)
arms=['O','C0','C1','D0','D1','R0','R1']
records=[];means=[];dec=[];scores=[];checks=[];pred=[]
org5=np.frombuffer(lzma.decompress(Path('../bioF7Org5/output.xz').read_bytes()),'u1').reshape(4,2,2,5,32,16)
def unpack(b):
    return np.unpackbits(b.reshape(32,16,4,4),axis=-1,bitorder='little').mean(2)
for si,s in enumerate(seeds):
    old=lzma.decompress(Path(f'../bioF7Org6/{s}.xz').read_bytes())
    base=np.unpackbits(np.frombuffer(old,'u1',offset=896).reshape(5,512,17,2,4)[4],axis=-1,bitorder='little')
    buf=lzma.decompress(Path(f'{s}.xz').read_bytes())
    assert buf[:768]==old[:768] and buf[1280:1408]==old[768:896]
    L=np.frombuffer(buf,'<i4',192).reshape(64,3)[::2,0]
    T,B,sg,r=np.frombuffer(buf,'<i4',128,768).reshape(32,4).T
    rd=np.frombuffer(buf,'<i4',32,1280)
    assert len(set(np.r_[L,T,B]))==96 and np.all(abs(sg)==1)
    assert np.all((L//32+1)%16==T//32)
    checks.append(dict(seed=s,fallback=sum(L//32!=B//32),randomJoined=sum(r[::2]==r[1::2]),
                       readOverlap=len(set(T)&set(rd)),positive=sum(sg>0)))
    _,y,seq=data(s);_,hist=schedule(s,seq)
    Y=contrast(y.reshape(1,4,4,8))[0]
    offset=1408;xs=[]
    for a,arm in enumerate(arms):
        raw=np.frombuffer(buf,'u1',512*64,offset).reshape(512,64)
        offset+=512*64
        l,t=unpack(raw[:,:16]),unpack(raw[:,16:32])
        d=raw[:,32:].reshape(32,16,32)/8
        if not a:
            assert np.array_equal(l.reshape(512,32),base[:,:4,0].mean(1))
            assert np.array_equal(d.reshape(512,32),base[:,9:,1].mean(1))
            pulse=t
        else:
            pulse=unpack(np.frombuffer(buf,'u1',512*16,offset).reshape(4,512,4).transpose(1,0,2))
            offset+=512*16
        xs.append(d)
        for site,z in [('L',l),('pulse',pulse),('T',t),('read',d)]:
            C=contrast(z.reshape(32,4,4,32))
            records.append(dict(seed=s,arm=arm,site=site,**measure(C),**transfer(C,Y),rate=z.mean()))
    assert offset==len(buf)
    x=np.ones((7,32,16,33));x[...,:32]=xs
    p,j=np.indices((32,16))
    for f in range(2):
        for task,target in enumerate([y[j],y[j^((p//2)%2)]]):
            W=np.zeros((7,33,8))
            for step,b in enumerate(seq):
                prev=hist[step,f+1];z=x[:,prev,b,None,:]
                W+=.05*z.transpose(0,2,1)*(target[prev,b]-z@W)/np.maximum(1,(z*z).sum(-1,keepdims=True)/8)
            v=(x.reshape(7,512,33)@W).reshape(7,32,16,8)
            top=np.argsort(-v,axis=-1,kind='stable')[...,:4]
            out=np.where(np.ptp(v,axis=-1)>0,(1<<top).sum(-1),0)
            assert np.array_equal(out[0],org5[si,f,task,4])
            pred.append(out.astype('u1').tobytes())
            ok=out==target@(1<<np.arange(8))
            for a,arm in enumerate(arms):
                te=ok[a,fold[1-f]]
                scores.append(dict(seed=s,arm=arm,fold=f,task=task,novel=100*te.mean(),four=100*te.reshape(-1,4).all(1).mean()))
    for site in ['L','pulse','T','read']:
        S={};E={}
        for name in 'OCDR':
            g=[v for v in records if v['seed']==s and v['arm'][0]==name and v['site']==site]
            S[name]=np.mean([v['specific'] for v in g])
            E[name]=np.mean([v['error'] for v in g])
            means.append(dict(seed=s,site=site,arm=name,S=S[name],e=E[name],Q=np.mean([v['Q'] for v in g])))
        if site in ['pulse','T']:
            def wins(a,b):
                return int(S[a]>max(0,S[b],S['R'],S['O']) and E[a]<min(1,E[b],E['R']))
            assert np.isfinite(list(S.values())+list(E.values())).all()
            dec.append(dict(seed=s,site=site,C=wins('C','D'),D=wins('D','C'),
               **{'vsO'+a:int(S[a]>max(0,S['O']) and E[a]<1) for a in 'CDR'}))
for name,rows in [('audit',checks),('detail',records),('means',means),('decision',dec),('scores',scores)]:
    save(name,rows)
Path('pred.xz').write_bytes(lzma.compress(b''.join(pred)))
print('site arm S e Q')
for site in ['L','pulse','T','read']:
    for a in 'OCDR':
        g=[r for r in means if r['arm']==a and r['site']==site]
        print(site,a,*[round(np.mean([r[k] for r in g]),7) for k in ('S','e','Q')])
for a in 'OCDR':
    print(a,'novel/four/history',*[round(np.mean([r[k] for r in scores if r['arm'][0]==a and r['task']==t]),6)
        for t,k in [(0,'novel'),(0,'four'),(1,'novel')]])
extra=lzma.decompress(Path('source.xz').read_bytes())
stride=1408+4*512*64
assert len(extra)==4*stride
ab=[];comp=[]
for i,s in enumerate(seeds):
    buf=extra[i*stride:(i+1)*stride]
    assert buf[:1408]==lzma.decompress(Path(f'{s}.xz').read_bytes())[:1408]
    Y=contrast(data(s)[1].reshape(1,4,4,8))[0]
    for a,raw in enumerate(np.frombuffer(buf,'u1',offset=1408).reshape(4,512,64)):
        C=contrast(unpack(raw[:,16:32]).reshape(32,4,4,32))
        ab.append(dict(seed=s,source='LLBB'[a],mirror=a%2,S=measure(C)['specific'],e=transfer(C,Y)['error']))
    sl,el,sb,eb=np.array([[v['S'],v['e']] for v in ab[-4:]]).reshape(2,2,2).mean(1).ravel()
    comp.append(dict(seed=s,SL=sl,eL=el,SB=sb,eB=eb,passed=int(sl>sb and el<eb)))
save('source',ab);save('paired',comp)
print('source SL eL SB eB')
print(*np.mean([[v[k] for k in ['SL','eL','SB','eB']] for v in comp],0))
