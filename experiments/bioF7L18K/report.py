from audit import *
import statistics as st
def mean(x):return st.mean(t for t in x if t is not None)
def pct(x):return 100*x.bit_count()/16
arms=['B0','R','S','K','U','KU']
metrics=[]
for p in [1,3]:
 for cap in [0,8]:
  for a in arms:
   for s in range(89030,89034):
    base=(s,a,p,cap) if a!='R' else (s,'R',1,0)
    def E(m='AB',ph=1,t=4096,tag='reset'):return ev[(*base,m,ph,t,tag)]
    def C(ph=1,m='AB'):return cost[(*base,m,ph,4096)]
    def A(*args,**kw):return E(*args,**kw)[0]&65535
    def B(*args,**kw):return E(*args,**kw)[0]>>16
    a0=A(ph=0);a1=A();b=B();x=A(tag='X1R0');y=A(tag='X0R1')
    r=dict(pg=p,cap=cap,arm=a,seed=s,A0=pct(a0),A1=pct(a1),drop=pct(a0)-pct(a1),
       retained=100*(a0&a1).bit_count()/a0.bit_count() if a0 else None,
       kept=(a0&a1).bit_count(),new=(a1&~a0).bit_count(),B=pct(b),Bonly=pct(B('B')),transfer=pct(b)-pct(B('B')),
       early=pct(B(t=512))-pct(B('B',t=512)),mixA=pct(A('mix')),mixB=pct(B('mix')),
       streamA0=pct(A(ph=0,tag='stream')),streamA=pct(A(tag='stream')),streamB=pct(B(tag='stream')),
       X1R0=pct(x),X0R1=pct(y),WA=C(0)[0],WB=C()[0],trialsA=C(0)[2],trialsB=C()[2],evalA=4096+C(0)[7],evalB=4096+C()[7],
       hitA=C(0)[1],hitB=C()[1],joint=int(min(pct(a1),pct(b))>=75))
    l00=E(ph=0)[1];l10=E(tag='X1R0')[1];l01=E(tag='X0R1')[1];l11=E()[1]
    r.update(loss0=l00,loss1=l11,internal=(l10-l00+l11-l01)/2,read=(l01-l00+l11-l10)/2,
             coupling=l11-l10-l01+l00)
    assert abs(r['internal']+r['read']-(l11-l00))<1e-10
    for t in (0,128,512,1024,2048,3072,4096):
        r['startA'+str(t)]=pct(A(ph=0,t=t))
        r['afterA'+str(t)]=pct(A(t=t))
        r['learnB'+str(t)]=pct(B(t=t))
        r['onlyB'+str(t)]=pct(B('B',t=t))
    if p==1 and cap==0:
        for name in ['recombine','shared','conflict']:
            mask=A(ph=0,tag=name)
            r[name]=pct(mask)
            r[name+'Held']=100*(a0&mask).bit_count()/a0.bit_count() if a0 else None
    metrics.append(r)
def write(file,rs):
    with open(file,'w') as f:
        w=csv.DictWriter(f,fieldnames=metrics[0],lineterminator='\n');w.writeheader();w.writerows(rs)
write('seeds.csv',metrics)
agg=[]
for p in [1,3]:
 for cap in [0,8]:
    def select(a):return [r for r in metrics if r['pg']==p and r['cap']==cap and r['arm']==a]
    print('pg',p,'cap',cap,'A0 A1 kept% B Bonly early mixA mixB streamA streamB WA WB')
    for a in arms:
        subset=select(a)
        u=dict(pg=p,cap=cap,arm=a)
        for k in list(subset[0])[4:]:
            values=[r[k] for r in subset if r[k] is not None]
            u[k]=st.mean(values) if values else None
        agg.append(u)
        print(a,*[round(u[k],2) if u[k]!=None else 'NA' for k in 'A0 A1 retained B Bonly early mixA mixB streamA streamB WA WB'.split()], 'joint',sum(r['joint'] for r in subset))
    for a,b in [('K','S'),('KU','K')]:
        diffs=[(round(x['retained']-y['retained'],3) if None not in (x['retained'],y['retained']) else None,x['B']-y['B']) for x,y in zip(select(a),select(b))]
        print(a,b,diffs,'pass',sum(i!=None and i>0 and j>=-6.25 for i,j in diffs))
    print('early K',[r['early'] for r in select('K')])
write('means.csv',agg)
misses=[(k,v[0]) for k,v in cost.items() if k[3]==8 and k[-1]==4096 and v[0]!=8]
print("W8 misses",len(misses),"of 200",misses)
print('primary A loss split, cross, relation')
for r in agg[:6]:
 print(r['arm'],*[round(r[k],4) if r[k]!=None else 'NA' for k in 'loss0 loss1 internal read X1R0 X0R1 recombine shared conflict recombineHeld sharedHeld'.split()])
