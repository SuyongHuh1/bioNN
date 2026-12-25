import csv,statistics as S
R={};K={'c8':8,'c16':16,'c24':24,'n16':16}
for r in csv.DictReader(open('cases.csv')):
    d={k:float(v) for k,v in r.items() if k not in('task','arm','seed') and v!=''}
    d['links']=d['near_links']+d['long_links'];d['kept']=d['steps']/100*K[r['task']]*15;d['weight']=d['links']/max(d['kept'],1e-9);d['ratio']=d['long_links']/d['near_links']
    R[r['task'],r['arm'],int(r['seed'])]=d
T=list(dict.fromkeys(k[0] for k in R));A=list(dict.fromkeys(k[1] for k in R));Z=sorted({k[2] for k in R});assert len(R)==len(T)*len(A)*len(Z)
V=lambda t,a,k:[R[t,a,s][k] for s in Z]
for t in T:
    print(t)
    for a in A:
        ks=['own','other','inside','unique','steps','kept','near_links','long_links','share','spread','gate']
        W=sum(V(t,a,'links'))/sum(V(t,a,'kept'))
        print(f"  {a:12s}",' '.join(f"{k} {S.mean(V(t,a,k)):.4g}" for k in ks if k in R[t,a,Z[0]]),f"weight {W:.0f}")
def J(n,x,c,up=True):
    m=S.mean(x);h=4*S.stdev(x)/len(x)**.5;lo,hi=m-h,m+h
    v='지지' if (lo>c if up else hi<c) else '기각' if (hi<c if up else lo>c) else '미결'
    print(f"{n}: {m:.2f} [{lo:.2f}, {hi:.2f}] 기준 {'>' if up else '<'} {c} {v}")
D=lambda t,a,b,k:[x-y for x,y in zip(V(t,a,k),V(t,b,k))]
print()
J('1 own c24 branch-L12',D('c24','branch','L12','own'),30)
for t in('c16','c24'):J(f'2 own {t} branch-random',D(t,'branch','random','own'),0)
J('3 links c24 branch/every',[x/y for x,y in zip(V('c24','branch','links'),V('c24','every','links'))],.85,False)
J('4 own c24 branch-every',D('c24','branch','every','own'),-8)
J('5 steps c24 branch-every',D('c24','branch','every','steps'),0)
for t in('c8','c24'):J(f'6 own {t} branch',V(t,'branch','own'),60)
J('7 long/near c24 branch-thin',V('c24','branch-thin','ratio'),1,False)
J('8 weight branch c24-c8',[x-y for x,y in zip(V('c24','branch','weight'),V('c8','branch','weight'))],0,False)
print('\n등록하지 않은 비교')
for t in('c8','c16','c24'):
    for a,b in(('branch','L12'),('branch','L15'),('branch','every'),('branch-miss','branch'),('branch-thin','L12')):
        for k in('own','steps'):J(f'{k} {t} {a}-{b}',D(t,a,b,k),0)
J('steps n16 branch-L12',D('n16','branch','L12','steps'),0)
for a in A:J(f'weight {a} c24-c8',[x-y for x,y in zip(V('c24',a,'weight'),V('c8',a,'weight'))],0,False)
J('weight branch-thin/L12 c24',[x/y for x,y in zip(V('c24','branch-thin','weight'),V('c24','L12','weight'))],1,False)
