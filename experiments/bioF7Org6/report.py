import csv,lzma,sys
import numpy as np
from pathlib import Path
sys.path.insert(0,'../bioF7L18N')
from learn import data,seeds,fold
arms=['F','S21','M21','S29','M29']
old=Path('../bioF7Org5')
ref=lzma.decompress((old/'raw.xz').read_bytes())
prev={(int(r['seed']),r['arm'],r['site']):float(r['normalized']) for r in csv.DictReader(open(old/'contrast.csv'))}
windows={'E':(29,33),'T':(38,46),'T1':(38,42),'T2':(42,46)}
rows=[];ticks=[];decision=[]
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
for si,s in enumerate(seeds):
    buf=lzma.decompress(Path(f'{s}.xz').read_bytes())
    stride=768+5*512*64
    oldbuf=ref[si*stride:(si+1)*stride]
    assert buf[:768]==oldbuf[:768]
    L=np.frombuffer(buf,'<i4',192).reshape(64,3)[::2,0]
    D=np.frombuffer(buf,'<i4',32,768)
    shared=np.intersect1d(L,D)
    assert len(set(L))==len(set(D))==32
    raw=np.frombuffer(buf,'u1',offset=896).reshape(5,512,17,2,4)
    x=np.unpackbits(raw,axis=-1,bitorder='little')
    o=np.frombuffer(oldbuf,'u1',offset=768).reshape(5,512,64)
    assert np.array_equal(raw[:,:,:4,0].reshape(5,512,16),o[:,:,16:32])
    assert np.array_equal(x[:,:,9:,1].sum(2),o[:,:,32:])
    for k in shared:
        assert np.array_equal(x[:,:,:,0,list(L).index(k)],x[:,:,:,1,list(D).index(k)])
    y=data(s)[1].reshape(4,4,8)
    Y=contrast(y[None])[0]
    assert np.any(Y)
    for m,arm in enumerate(arms):
        g={}
        for i,(site,ids) in enumerate(zip('LD',[L,D])):
            C=contrast(x[m,:,:,i].reshape(32,4,4,17,32).astype(float))
            for t in range(17):
                ticks.append(dict(seed=s,arm=arm,site=site,t=t+29,**measure(C[:,:,t])))
            for w,(a,b) in windows.items():
                z=C[:,:,a-29:b-29].mean(2)
                for subset,mat in [('full',z),('only',z[...,~np.isin(ids,shared)])]:
                    r=dict(seed=s,arm=arm,site=site,window=w,subset=subset,overlap=len(shared),
                        **measure(mat),**transfer(mat,Y))
                    rows.append(r)
                    if subset=='full':
                        g[site+w]=r
                        if site+w in ('LE','DT'):
                            assert np.isclose(r['Q'],prev[s,arm,['local','read'][i]])
        e=g['LE'];q=e['Q']
        peak=max(r['Q'] for r in ticks[-17:] if np.isfinite(r['Q']))
        decision.append(dict(seed=s,arm=arm,LE=q,LT=g['LT']['Q'],DE=g['DE']['Q'],DT=g['DT']['Q'],
            Dpeak=peak,ratio=peak/q if q else np.nan,common=e['common'],specific=e['specific'],error=e['error'],
            temporal=int(q>0 and g['LT']['Q']<=q/4),spatial=int(q>0 and g['DE']['Q']<=q/4),
            common75=int(q>0 and e['common']>=.75*q),specific75=int(q>0 and e['specific']>=.75*q),
            transfer=int(e['error']<1)))
save('windows',rows);save('ticks',ticks);save('decision',decision)
print('M29 site window subset Q common specific error')
for subset in ['full','only']:
    for site in 'LD':
        for w in windows:
            group=[r for r in rows if r['arm']=='M29' and r['site']==site and r['window']==w and r['subset']==subset]
            print(site,w,subset,*[round(np.mean([r[k] for r in group]),7) for k in ['Q','common','specific','error']])
print(*decision[0])
for r in decision:
    if r['arm']=='M29':print(*r.values())
