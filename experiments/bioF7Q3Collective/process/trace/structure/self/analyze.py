import csv,random,collections,sys
H="seed,d,mix,env,route,rule,arm,point,pre,graph,sep,pair,ok,seen,s,e,p,a,b,c,d0".split(',')
R=collections.defaultdict(dict)
for f in sys.argv[1:]:
    for r in csv.reader(open(f)):
        if len(r)<40 or r[6] not in('q8','free') or r[7] not in('e6','e24','mix24'):continue
        R[tuple(r[1:4])+(r[5],r[6],r[7])][int(r[0])]=dict(zip(H[8:],map(float,r[8:21])))
m=lambda d,k:100*sum(v[k] for v in d.values())/len(d)
def diff(x,y):
    D=[100*(x[s]['ok']-y[s]['ok']) for s in x]; g=random.Random(7); b=sorted(sum(g.choices(D,k=len(D)))/len(D) for _ in range(2000)); return f"{sum(D)/len(D):+6.2f} [{b[50]:+.2f},{b[1949]:+.2f}]"
for pt in('e6','e24','mix24'):
  print('==',pt,'noBB d0')
  for e in('both','burst','gridR','iid','skew','mix'):
    k=('0','noBB',e); t=R[k+('tag','q8',pt)];n=R[k+('nest','q8',pt)];s=R[k+('self','free',pt)];s2=R[k+('self','q8',pt)]
    print(f"{e:6} n{len(s)} tag {m(t,'ok'):6.2f} nest {m(n,'ok'):6.2f} SELF {m(s,'ok'):6.2f} (표지있음 {m(s2,'ok'):6.2f}) d-nest {diff(s,n)} d-tag {diff(s,t)} chains {m(t,'graph'):.1f}/{m(n,'graph'):.1f}/{m(s,'graph'):.1f} A {m(s,'a'):.1f} C오전파 {m(s,'c'):.1f} 완주 {sum(v['ok']==1 for v in t.values())}/{sum(v['ok']==1 for v in n.values())}/{sum(v['ok']==1 for v in s.values())}")
print('== 모든 조합 e6 d-nest')
for d in '01':
  for mx in('noBB','noAA','noBA','noAB'):
    print(d,mx,' | '.join(f"{e} {m(R[d,mx,e,'self','free','e6'],'ok'):.1f} vs {m(R[d,mx,e,'nest','q8','e6'],'ok'):.1f}, 분리 {m(R[d,mx,e,'self','free','e6'],'sep'):.0f}" for e in('both','burst','gridR','iid','skew','mix')))
