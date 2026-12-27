from measure import *
L=Path('../bioF7L18L')
def read(n):return list(csv.DictReader(open(n)))
def save(n,rows):
    with open(n,'w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader();w.writerows(rows)
pred=[];seeds=[];items=[];windows=[]
for s in range(89030,89034):
    a,rd,keep=states(s)
    X=feat(a,rd)
    stream=X[544:].reshape(16,2,32).transpose(1,0,2).reshape(32,32)
    reset=X[512:544];y=np.empty((32,8))
    for tag,k,h,*v in csv.reader(open(L/'features.csv')):
        if int(k)!=s:continue
        if tag=='order':
            if h=='0':seq=bytes.fromhex(v[0])
        else:
            j=int(v[0]);y[j]=list(v[1])
            assert np.array_equal((stream if int(h) else reset)[j]*8,np.array(list(v[2]),float))
    W=np.zeros((33,8))
    for j in seq:
        b=np.append(reset[j],1.)
        W+=.05*np.outer(b,y[j]-b@W)/max(1,b@b/8)
    Y=y[:16].astype(bool)
    B=np.concatenate([reset[None,:16],stream[None,:16],X[:512].reshape(32,16,32)])
    scores=B@W[:-1]+W[-1]
    out=np.zeros_like(scores,dtype=bool)
    np.put_along_axis(out,np.argsort(-scores,axis=2,kind='stable')[:,:,:4],True,axis=2)
    out[np.ptp(scores,axis=2)==0]=False
    ok=(out==Y).all(2)
    margin=np.where(Y,scores,np.inf).min(2)-np.where(Y,-np.inf,scores).max(2)
    assert np.array_equal(ok,margin>0)
    ref=next(r for r in read(L/'seeds.csv') if int(r['seed'])==s and r['arm']=='R')
    assert list(ok[:2].mean(1)*100)==[float(ref['A0']),float(ref['stream0'])]
    for i in range(34):
        for j in range(16):
            pred.append(dict(seed=s,p=i-2,j=j,out=int(out[i,j]@(1<<np.arange(8))),ok=int(ok[i,j]),margin=margin[i,j]))
    for j in range(16):items.append(dict(seed=s,j=j,reset=int(ok[0,j]),hits=ok[2:,j].sum()))
    acc=ok.mean(1)*100
    r=dict(seed=s,reset=acc[0],stream=acc[1],one=acc[2:].mean(),low=acc[2:].min(),high=acc[2:].max(),
           held=100*ok[2:,ok[0]].mean(),resetMargin=margin[0].mean(),oneMargin=margin[2:].mean())
    rows=[v for v in read('time.csv') if int(v['seed'])==s]
    for win,start,end in [('early',4,7),('common',25,28),('end',43,46),('read',46,47)]:
        q={k:np.mean([float(v[k]) for v in rows[start:end]]) for k in 'DPHG'}
        q['ratio']=q['G']/q['D'] if q['D'] else np.nan
        windows.append(dict(seed=s,window=win,**q))
        if win=='common':r.update(selective=int(q['D']>q['H'] and q['ratio']>=.5),drop12=int(r['reset']-r['one']>=12.5))
    seeds.append(r)
for name,v in [('predictions',pred),('seeds',seeds),('items',items),('windows',windows)]:save(name+'.csv',v)
for win in ['early','common','end','read']:
    print(win,*[round(np.mean([r[k] for r in windows if r['window']==win]),6) for k in ['D','P','H','G','ratio']])
print({k:float(np.mean([r[k] for r in seeds])) for k in seeds[0] if k!='seed'})
