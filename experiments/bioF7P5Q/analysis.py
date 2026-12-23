import csv,glob
import numpy as np
R={};A=[]
for f in sorted(glob.glob('raw/*.csv')):
    c,u=f.split('/')[1][:-4].rsplit('_',1);d={l.split(',')[0]:l.strip().split(',')[2:] for l in open(f)};v=lambda k:[float(x) for x in d[k]];s=lambda k:[float(x.split('/')[0]) for x in d[k]]
    if c.startswith('back'): r={'m':[sum(s('S2')),sum(s('S0'))],'y':[100*v('G')[6],100*v('G')[5]],'x':v('G')[:4],'U':v('U'),'D':[]}
    else: r={'m':[sum(s('S%d'%i)) for i in (1,0,2)],'y':[100*v('G1')[8],100*v('G2')[8]],'x':v('G1')[:3]+[v('G1')[6]],'U':[v('U')[i] for i in (0,1,3)],'D':v('D')}
    R.setdefault(c,[]).append((int(u),r));A.append([c,u]+[' '.join('%g'%x for x in r[k]) for k in 'myxUD'])
g=lambda c,k:np.array([r[k] for _,r in sorted(R[c],key=lambda r:r[0])],float);T=lambda c:g(c,'m')[:,0];Y=lambda c:g(c,'y')[:,0]
def ci(t,d,z=''): m=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5;print('   %s %+.3f [%.3f, %.3f]%s (n%d)'%(t,m,m-e,m+e,z,len(d)))
C=('s-fixed','s-own','s-err','s-own-cellerr','s64-fixed','s64-err','b-own','b-err','b64-own','b64-err')
print('조건 | 담긴 수, 단서 1개 (0개, 2개) | 알아봄 %, 감각 1개 (2개) | 같은 자극 1·2·3틱 닮음, 다른 자극 3틱 | 연결: 세포끼리, 나가는 것, 들어오는 것, 모두 | 세포 하나가 켜지는 자극 수, 전용 비율 %')
for c in C: m,y,x,U,D=[g(c,k).mean(0) for k in 'myxUD'];print('  %-14s %.1f (%.1f %.1f) | %.1f (%.1f) | %.3f %.3f %.3f %.3f | %.0f %.0f %.0f %.0f | %.2f %.1f'%(c,m[0],m[1],m[2],y[0],y[1],*x,*U,U.sum(),D[1],100*D[3]))
print('P5M의 두 무리 | 담긴 수 B→감각, A→감각 | 알아봄 % B, A | 닮음 A 같은·다른, B 같은·다른 | A→B 연결')
for c in ('back-count','back-err'): m,y,x,U=[g(c,k).mean(0) for k in 'myxU'];print('  %-11s %.1f %.1f | %.1f %.1f | %.3f %.3f %.3f %.3f | %.0f'%(c,*m,*y,*x,U[2]))
print('판정')
for t,a,b in (('1 작은 회로: 어긋남-제 모양','s-err','s-own'),('2 작은 회로: 어긋남-안 배움','s-err','s-fixed'),('5 큰 회로 64경험: 어긋남-제 모양','b64-err','b64-own')): ci(t+', 알아봄',Y(a)-Y(b),'%p');ci(t+', 담긴 수',T(a)-T(b))
ci('3 세포끼리 어긋남-없음, 알아봄',Y('s-own-cellerr')-Y('s-own'),'%p');ci('4 뒤 무리: 어긋남-횟수, 알아봄',Y('back-err')-Y('back-count'),'%p');ci('6 큰 회로 32경험: 어긋남-제 모양, 담긴 수',T('b-err')-T('b-own'))
print('보조');ci('큰 회로 32경험: 어긋남-제 모양, 알아봄',Y('b-err')-Y('b-own'),'%p');ci('작은 회로 64경험: 어긋남-안 배움, 담긴 수',T('s64-err')-T('s64-fixed'));ci('작은 회로 64경험: 어긋남-안 배움, 알아봄',Y('s64-err')-Y('s64-fixed'),'%p')
ci('어긋남끼리: 큰-작은 회로, 32경험',T('b-err')-T('s-err'));ci('모든 연결, 작은 회로: 어긋남-안 배움',g('s-err','U').sum(1)-g('s-fixed','U').sum(1));ci('모든 연결, 큰 회로 32경험: 어긋남-제 모양',g('b-err','U').sum(1)-g('b-own','U').sum(1));ci('전용 비율, 큰 회로 64경험: 어긋남-제 모양',100*(g('b64-err','D')[:,3]-g('b64-own','D')[:,3]),'%p');ci('뒤 무리: 어긋남-횟수, 담긴 수',T('back-err')-T('back-count'));ci('뒤 무리 어긋남: 알아봄 B-A',g('back-err','y')[:,0]-g('back-err','y')[:,1],'%p')
with open('cases.csv','w',newline='') as o:
    w=csv.writer(o,lineterminator='\n');w.writerow(['config','seed','stored','recognized','similarity','connections','cell_sharing']);w.writerows(A)
