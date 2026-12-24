import csv,sys,math
R=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'cases.csv')))
m=lambda g,a,k='acc4096':{r['seed']:float(r[k]) for r in R if r['gap']==g and r['arm']==a}
def ci(x):
    n=len(x);a=sum(x)/n;s=math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return a,a-4.5*s,a+4.5*s
for g in('0','24'):
    for a in('L14','flow','random'):
        q=[r for r in R if r['gap']==g and r['arm']==a]
        print(f"구간 {g:2s} {a:6s} 1024회 {ci(list(m(g,a,'acc1024').values()))[0]:5.1f} 4096회 {ci(list(m(g,a).values()))[0]:5.1f} 만점 {sum(int(r['perfect']) for r in q)}/{sum(int(r['circuits']) for r in q)}")
def out(n,t,A,B,z=0):
    c=ci([A[k]-B[k] for k in A]);print(f'{n} {t}: {c[0]:+.1f} [{c[1]:+.1f}, {c[2]:+.1f}]','지지' if c[1]>z else '기각' if c[2]<z else '미결')
print('판정 (4096회, 시드 짝차 평균 ±4.5 표준오차, %p)')
out(1,'L14: 구간 없음 - 구간 24',m('0','L14'),m('24','L14'))
out(2,'구간 24: flow - L14',m('24','flow'),m('24','L14'))
out(3,'구간 24: flow - random',m('24','flow'),m('24','random'))
out(4,'구간 없음: flow - L14 (>-8)',m('0','flow'),m('0','L14'),-8)
