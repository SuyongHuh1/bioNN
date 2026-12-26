from pathlib import Path
import csv,numpy as np
def rows(f):return csv.reader(Path(f).read_text().splitlines())
def ci(v):
    m=v.mean();h=4.5*v.std(ddof=1)/len(v)**.5
    return f'{m:+.4f} [{m-h:+.4f},{m+h:+.4f}]'
ref={}
for i,_,a,r,t,c,*v in rows('../bioF7Q3Relay11/newE.csv'):
    if (a,r,c)==('T','40','0'):ref[int(i),t]=list(map(int,v))
examples=['seed,id,A,predB,realB,trueY,t,ih,Ic,Vc,Mc,Pc,Bc,Ac,gc,Oc,Iw,Vw,Mw,Pw,Bw,Aw,gw,Ow']
for block in (488,489):
    out=[];worst=0;checks=0
    for seed in range(block*1000,block*1000+16):
        data={}
        for typ,*l in rows(f'{seed}.txt'):
            if typ=='error':worst=max(worst,float(l[0]));continue
            if typ=='example':examples.append(','.join([str(seed)]+l));continue
            g,i,r,a,*v=l
            data.setdefault((g,int(r),int(a)),{})[int(i)]=list(map(float,v))
        def get(g,r=40,a=0):
            d=data[g,r,a];return np.array([d[i] for i in sorted(d)])
        def stats(z):
            c,w=z[:,:2].T
            return [len(z),sum(c>w),sum(c<w),sum(c+w==0),sum((c==w)&(c>0))]
        if block==488:
            for t,z in [('K',np.vstack([get('same'),get('diff')])),('H',get('H'))]:
                assert stats(z)==ref[seed,t],(seed,t,stats(z),ref[seed,t])
                checks+=1
        for g in ('diff','same','H'):
            for r in (5,40):
                z=get(g,r);c,w,p,b,ft,fw,mc,mw,ih,ap,tp,ab,tb=z[:,:13].T
                proj=z[:,13::2];cross=z[:,14::2]
                sign=proj.sum(axis=1);dec=c!=w;strong=b>p;wrong=w>c
                row=dict(seed=seed,group=g,r=r,n=len(c),hit=100*np.mean(c>w),wrong=100*wrong.mean(),silent=100*np.mean(c+w==0),pred=p.mean(),real=b.mean(),nStrong=sum(strong),nSW=sum(strong&wrong),nWrong=sum(wrong),nDec=sum(dec),nLin=sum(dec&((sign>0)==(c>w))),nPeak=sum(dec&((mc>mw)==(c>w))),nWrongPos=sum(wrong&(sign>0)),firstC=100*np.mean(ft<fw),firstW=100*np.mean(fw<ft),firstEq=100*np.mean((fw==ft)&(fw<99)),peakC=mc.mean(),peakW=mw.mean(),inh=ih.mean(),Ip=ap.mean(),Ib=ab.mean(),tp=tp.sum()/ap.sum() if ap.sum() else np.nan,tb=tb.sum()/ab.sum() if ab.sum() else np.nan,net=sign.mean())
                for j,k in enumerate('PBAgO'):
                    row[k]=proj[:,j].mean()
                    row['alt'+k]=cross[:,j].mean()
                if r==40:
                    for a,k in enumerate(['cutP','cutB','delayP','delayB','cutA','cutg'],1):
                        v=get(g,r,a);row[k]=100*np.mean(v[:,0]>v[:,1])
                out.append(row)
    print(block,'matches',checks,'max current error',worst)
    assert worst<=1e-4
    with open(f'seeds{block}.csv','w') as f:
        wr=csv.DictWriter(f,fieldnames=list(out[-1]));wr.writeheader()
        for row in out:wr.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in row.items()})
    for g in ('diff','same','H'):
        def v(k,r=40):return np.array([d[k] for d in out if d['r']==r and d['group']==g],float)
        print(g)
        for r in (5,40):
            print(r,' '.join(f'{k}={v(k,r).mean():.4f}' for k in 'hit wrong silent pred real firstC firstW firstEq peakC peakW inh Ip Ib tp tb net P B A g O'.split()))
            print('pooled',*(f'{k}={v(k,r).sum():.0f}' for k in 'n nStrong nSW nWrong nWrongPos nDec nLin nPeak'.split()))
        print('delta hit pp',*(k+':'+ci(v(k)-v('hit')) for k in ['cutP','cutB','delayP','delayB','cutA','cutg']))
        if g=='diff':
            w=[];h=[]
            for k in 'PBAgO':
                x=v(k,5);y=v(k);u=v('alt'+k,5);z=v('alt'+k)
                w.append((u-x+y-z)/2);h.append((z-x+y-u)/2)
                print(k,'delta',ci(y-x),'weights',ci(w[-1]),'history',ci(h[-1]))
            assert np.allclose(sum(w)+sum(h),v('net')-v('net',5))
            print('total',ci(v('net')-v('net',5)),'weights',ci(sum(w)),'history',ci(sum(h)))
Path('examples.csv').write_text('\n'.join(examples)+'\n')
