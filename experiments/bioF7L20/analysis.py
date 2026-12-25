import csv,statistics as S
R={};K={'c8':8,'c24':24,'n16':16}
for r in csv.DictReader(open('cases.csv')):
    d={k:float(v) for k,v in r.items() if k not in('task','arm','seed') and v!=''}
    d['links']=d['near_links']+d['long_links'];d['kept']=d['steps']/100*K[r['task']]*15;d['weight']=d['links']/max(d['kept'],1e-9)
    R[r['task'],r['arm'],int(r['seed'])]=d
T=list(dict.fromkeys(k[0] for k in R));A=list(dict.fromkeys(k[1] for k in R));Z=sorted({k[2] for k in R});assert len(R)==len(T)*len(A)*len(Z)
V=lambda t,a,k:[R[t,a,s][k] for s in Z]
for t in T:
    print(t)
    for a in A:
        ks=['own','other','inside','unique','steps','near_links','long_links','links','share','spread']
        print(f"  {a:10s}",' '.join(f"{k} {S.mean(V(t,a,k)):.4g}" for k in ks if k in R[t,a,Z[0]]),f"weight {sum(V(t,a,'links'))/sum(V(t,a,'kept')):.0f}")
def J(n,x,c,up=True):
    m=S.mean(x);h=4*S.stdev(x)/len(x)**.5;lo,hi=m-h,m+h
    v='지지' if (lo>c if up else hi<c) else '기각' if (hi<c if up else lo>c) else '미결'
    print(f"{n}: {m:.2f} [{lo:.2f}, {hi:.2f}] 기준 {'>' if up else '<'} {c} {v}")
D=lambda t,a,b,k:[x-y for x,y in zip(V(t,a,k),V(t,b,k))]
print()
J('1 spread stim-only-branch',D('c24','stim-only','branch','spread'),0)
J('2 own branch-no-yield',D('c24','branch','no-yield','own'),20)
J('3 own cell-L12',D('c24','cell','L12','own'),30)
J('4 own cell-branch',D('c24','cell','branch','own'),-10)
J('5 steps cell-branch',D('c24','cell','branch','steps'),0,False)
J('6 links one/branch',[x/y for x,y in zip(V('c24','one','links'),V('c24','branch','links'))],.6,False)
J('7a own one-L12',D('c24','one','L12','own'),10)
J('7b own one-branch',D('c24','one','branch','own'),0,False)
J('8 steps one-L12',D('c24','one','L12','steps'),0)
J('9 weight one c24-c8',[x-y for x,y in zip(V('c24','one','weight'),V('c8','one','weight'))],0,False)
print('\n등록하지 않은 비교')
for t in T:
    for a in('cell','one'):
        for k in('own','steps','links'):J(f'{k} {t} {a}-branch',D(t,a,'branch',k),0)
    J(f'steps {t} one-L12',D(t,'one','L12','steps'),0)
J('spread c24 one-branch',D('c24','one','branch','spread'),0,False)
