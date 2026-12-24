import csv,sys,math
R=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'cases.csv')))
m=lambda a,l:{r['seed']:float(r[f'acc{l}']) for r in R if r['arm']==a and r[f'acc{l}']}
def ci(x):
    n=len(x);a=sum(x)/n;s=math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return a,a-4.5*s,a+4.5*s
for a in('L14','flow','random','during'):
    q=[r for r in R if r['arm']==a];print(f"{a:6s} "+' '.join(f"{l}회 {ci(list(m(a,l).values()))[0]:5.1f}" for l in(1024,4096,16384) if m(a,l))+f" 만점 {sum(int(r['perfect']) for r in q)}/{sum(int(r['circuits']) for r in q)}")
def out(n,t,c,z=0):print(f'{n} {t}: {c[0]:+.1f} [{c[1]:+.1f}, {c[2]:+.1f}]','지지' if c[1]>z else '기각' if c[2]<z else '미결')
d=lambda a,b,l:ci([m(a,l)[k]-m(b,l)[k] for k in m(a,l)])
print('판정 (시드 짝차 평균 ±4.5 표준오차, %p)')
out(1,'16384회: flow - L14',d('flow','L14',16384))
out(2,'16384회: flow (>80)',ci(list(m('flow',16384).values())),80)
out(3,'16384회: flow - random',d('flow','random',16384))
out(4,'4096회: L14 - during',d('L14','during',4096))
c=ci([(m('flow',16384)[k]-m('flow',4096)[k])-(m('L14',16384)[k]-m('L14',4096)[k]) for k in m('flow',4096)]);out(5,'4096회 뒤 더 오른 양: flow - L14',c)
