import csv,sys,math
R=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'cases.csv')))
m=lambda g,a,k='acc4096':{r['seed']:float(r[k]) for r in R if r['gap']==g and r['arm']==a}
def ci(x):
    n=len(x);a=sum(x)/n;s=math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return a,a-4.5*s,a+4.5*s
for g,a in dict.fromkeys((r['gap'],r['arm']) for r in R):
    q=[r for r in R if r['gap']==g and r['arm']==a];f=lambda k:sum(float(r[k]) for r in q)/len(q)
    print(f"구간 {g:2s} {a:6s} 1024회 {f('acc1024'):5.1f} 4096회 {f('acc4096'):5.1f} 만점 {sum(int(r['perfect']) for r in q)}/{sum(int(r['circuits']) for r in q)} 수정 {f('edits'):.0f}"+(f" 줄 {f('lines'):.1f}" if 'lines' in q[0] else ''))
def out(n,t,x,z=0,up=True):
    c=ci(x);ok,no=(c[1]>z,c[2]<z) if up else (c[2]<z,c[1]>z);print(f'{n} {t}: {c[0]:+.1f} [{c[1]:+.1f}, {c[2]:+.1f}]','지지' if ok else '기각' if no else '미결')
def d(g,a,b,k='acc4096'):A,B=m(g,a,k),m(g,b,k);return [A[s]-B[s] for s in A]
print('판정 (4096회, 시드 짝차 평균 ±4.5 표준오차, %p)')
out(1,'구간 24: still - L14',d('24','still','L14'))
out(2,'구간 24: still - flow',d('24','still','flow'))
out(3,'구간 24: still - sham',d('24','still','sham'))
out(4,'구간 24: still (>75)',list(m('24','still').values()),75)
out(5,'구간 24: still (<95)',list(m('24','still').values()),95,False)
out(6,'구간 없음: still - L14 (>-8)',d('0','still','L14'),-8)
print('보조')
out('-','구간 24: sham - L14',d('24','sham','L14'))
