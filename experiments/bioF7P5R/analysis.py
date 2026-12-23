import csv,glob
import numpy as np
R={};A=[]
for f in sorted(glob.glob('raw/*.csv')):
    c,u=f.split('/')[1][:-4].rsplit('_',1);d={l.split(',')[0]:l.strip().split(',')[2:] for l in open(f)};v=lambda k:np.array([float(x) for x in d[k]]);s=lambda k,j=0:sum(float(x.split('/')[j]) for x in d[k])
    n,i=v('N'),v('I');b=i[-8:][n[-8:]<12];x=np.array([float(q.split('/')[0]) for q in d['S0']])
    r={'S':[s('S0'),s('S1'),s('S2')],'T':[s('S0',1),s('S1',1)],'C':[s('C0'),s('C1')],'Y':[100*v('G1')[8],100*v('G2')[8]],'K':[100*v('K')[0],100*v('K')[2],v('K')[3]],'B':[100*b.mean() if len(b) else np.nan],'F':[100*x[(n>=a)&(n<z)].mean() if ((n>=a)&(n<z)).any() else np.nan for a,z in ((2,12),(12,32),(32,80),(80,257))],'U':[v('U')[j] for j in (0,1,3)],'D':[v('D')[1],100*v('D')[3]],'M':list(v('G1')[[0,2]])}
    R.setdefault(c,[]).append((int(u),r));A.append([c,u]+[' '.join('%g'%x for x in r[k]) for k in 'STCYKBFUDM'])
g=lambda c,k:np.array([r[k] for _,r in sorted(R[c],key=lambda r:r[0])],float)
def ci(t,d,z=''): d=d[~np.isnan(d)];m=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5;print('   %s %+.3f [%.3f, %.3f]%s (n%d)'%(t,m,m-e,m+e,z,len(d)))
print('조건 | 담긴 수 감각, 단서 0·1·2 | 두 걸음 0·1 | 무리 0·1 | 알아봄 % 1개·2개 | 처음 보는 것 가르기 %, 조각 세포 % (여러 자극에 켜지는 세포 수) | 마지막 8의 스친 일 직후 % | 단서 0, 겪은 횟수 2-11·12-31·32-79·80- % | 연결 끼리, 모두 | 세포 하나가 켜지는 자극, 전용 % | 닮음 1틱·3틱')
for c in ('same-fixed','same-err','big2-own','big2-err','rand-err','part-fixed','part-own','part-err','part-err-reach16','part-err-fire'):
    m={k:np.nanmean(g(c,k),0) for k in 'STCYKBFUDM'};q=lambda k:' '.join('%.1f'%x for x in m[k]);print('  %-17s %s | %s | %s | %s | %.1f %.1f (%.0f) | %.1f | %s | %.0f %.0f | %.2f %.1f | %.3f %.3f'%(c,q('S'),q('T'),q('C'),q('Y'),*m['K'],m['B'][0],q('F'),m['U'][0],m['U'].sum(),*m['D'],*m['M']))
dd=lambda a,b,k,j:g(a,k)[:,j]-g(b,k)[:,j]
print('판정');e='part-err'
ci('1 똑같은 경험, 담긴 수: 어긋남-안 배움',dd('same-err','same-fixed','S',0));ci('2 스친 일 직후: 어긋남-안 배움',dd('same-err','same-fixed','B',0),'%p');ci('3 큰 회로 2개 바뀜, 담긴 수: 어긋남-제 모양',dd('big2-err','big2-own','S',1))
ci('4a 조각, 알아봄: 어긋남-안 배움',dd(e,'part-fixed','Y',0),'%p');ci('4b 조각, 담긴 수: 어긋남-안 배움',dd(e,'part-fixed','S',1));ci('5 조각 세포: 어긋남-안 배움',dd(e,'part-fixed','K',1),'%p')
ci('6a 담긴 수: 닿는 범위 절반-전체',dd('part-err-reach16',e,'S',1));ci('6b 조각 세포: 닿는 범위 절반-전체',dd('part-err-reach16',e,'K',1),'%p');ci('7a 처음 보는 것: 켜질 때도-배울 때만',dd('part-err-fire',e,'K',0),'%p');ci('7b 조각 세포: 켜질 때도-배울 때만',dd('part-err-fire',e,'K',1),'%p');ci('8 담긴 수: 조각-무작위',dd(e,'rand-err','S',1))
print('보조');ci('똑같은 경험, 알아봄: 어긋남-안 배움',dd('same-err','same-fixed','Y',0),'%p');ci('큰 회로 2개 바뀜, 알아봄: 어긋남-제 모양',dd('big2-err','big2-own','Y',0),'%p');ci('큰 회로 2개 바뀜, 모든 연결: 어긋남-제 모양',g('big2-err','U').sum(1)-g('big2-own','U').sum(1));ci('조각, 무리로 읽은 담긴 수: 어긋남-안 배움',dd(e,'part-fixed','C',1));ci('조각, 처음 보는 것: 어긋남-안 배움',dd(e,'part-fixed','K',0),'%p');ci('조각, 처음 보는 것: 어긋남-제 모양',dd(e,'part-own','K',0),'%p');ci('담긴 수: 켜질 때도-배울 때만',dd('part-err-fire',e,'S',1));ci('조각, 담긴 수: 무리-감각',g(e,'C')[:,1]-g(e,'S')[:,1])
with open('cases.csv','w',newline='') as o:
    w=csv.writer(o,lineterminator='\n');w.writerow(['config','seed','stored_sense','two_step','stored_group','recognized','novel_and_part_cells','brief_just_after','kept_by_times','connections','cell_sharing','similarity']);w.writerows(A)
