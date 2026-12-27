from learn import *
def save(name,r):
    with open(name+'.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=r[0],lineterminator='\n')
        w.writeheader();w.writerows(r)
def get(v,f,a):
    ids=fold[f];other=fold[1-f]
    if a=='S':
        z=v[3+ids]
        return [z[:,32],z[np.arange(16),ids],z[:,other],z[:,33]]
    z=v[f+1 if a=='M' else 0]
    return [z[32],z[ids],z[other],z[33]]
def both(q):return (q[...,I]&q[...,I^2]).mean()*100
I=np.array([0,1,4,5,8,9,12,13])
cols=['reset','seen','novel','stream']
arms=['R','M','S']
pred=load('pred',(4,7,35,34,16),'u1')
weights=load('weights',(4,35,33,8),'<f8')
results=[];summary=[];curves=[];paired=[];cosines=[]
for si,s in enumerate(seeds):
    X,Y,seq=data(s)
    p,ok,margin=evaluate(X,Y,weights[si])
    assert np.array_equal(p,pred[si,-1])
    for v in csv.DictReader(open(M/'predictions.csv')):
        if int(v['seed'])!=s:continue
        h=int(v['p']);h=h if h>=0 else 34+h
        j=int(v['j'])
        assert p[0,h,j]==int(v['out']) and abs(margin[0,h,j]-float(v['margin']))<1e-12
    u,v=(X[fold][:,:,I,:32]-X[fold][:,:,I^2,:32]).mean(1)
    for j,r,q in zip(I,u,v):
        den=np.linalg.norm(r)*np.linalg.norm(q)
        cosines.append(dict(seed=s,j=j,dot=r@q,cosine=r@q/den if den else None))
    for ti,t in enumerate(steps):
        good=pred[si,ti]==(Y@(1<<np.arange(8)))
        for a in arms:
            d=dict(seed=s,t=t,arm=a)
            for f in range(2):
                g=get(good,f,a)
                r=dict(seed=s,fold=f,arm=a)
                for k,part in zip(cols,g):
                    r[k]=100*part.mean()
                    d[k]=d.get(k,0)+r[k]/2
                    if t==4096:r[k+'Pair']=both(part)
                if t==4096:
                    for k,part in zip(cols,get(margin,f,a)):r[k+'Margin']=part.mean()
                    results.append(r)
            curves.append(d)
    by={}
    for a in arms:
        rr=[r for r in results if r['seed']==s and r['arm']==a]
        d=dict(seed=s,arm=a)
        for k in list(rr[0])[3:]:d[k]=np.mean([r[k] for r in rr])
        summary.append(d);by[a]=d
    m,b,h=[by[a] for a in ['M','R','S']]
    gain=m['novel']-b['novel'];gap=m['seen']-m['novel'];single=h['seen']-m['seen']
    paired.append(dict(seed=s,gain=gain,gap=gap,Sgap=single,partial=int(gain>=6.25 and gap<=6.25),
                       recovery=int(m['novel']>=b['reset']-6.25),fixed=int(single>=12.5)))
for n,r in [('folds',results),('seeds',summary),('decisions',paired),('curves',curves),('cosines',cosines)]:save(n,r)
print('arm',*list(summary[0])[2:])
for a in arms:
    print(a,*[round(np.mean([r[k] for r in summary if r['arm']==a]),6) for k in list(summary[0])[2:]])
for k in ['partial','recovery','fixed']:print(k,sum(r[k] for r in paired),'/ 4')
print('mean cosine',np.mean([r['cosine'] for r in cosines if r['cosine']!=None]))
