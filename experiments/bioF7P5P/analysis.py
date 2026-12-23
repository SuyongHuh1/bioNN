import csv,glob
import numpy as np
R={};A=[]
for f in sorted(glob.glob('raw/*.csv')):
    c,u=f.split('/')[1][:-4].rsplit('_',1);d={l.split(',')[0]:l.strip().split(',')[2:] for l in open(f)};r={'u':int(u),'n':[int(x) for x in d['N']],'I':[float(x) for x in d['I']],'U':[float(x) for x in d['U']],'G':[float(x) for k in '12' for x in d['G'+k]]}
    for k in 'SC':
        for i in '012': r[k+i],r[k+i+'t']=zip(*[[float(y) for y in x.split('/')] for x in d[k+i]])
    R.setdefault(c,[]).append(r);A.append([c,u]+[' '.join('%g'%x for x in r[k]) for k in ('n','I','U','G','S0','S1','S2','S1t','C1')])
g=lambda c,k:np.array([r[k] for r in sorted(R[c],key=lambda r:r['u'])],float);T=lambda c,k='S1':g(c,k).sum(1);S1=lambda c:g(c,'G')[:,0];Y=lambda c:100*g(c,'G')[:,8];W=lambda c:g(c,'U')[:,0];L=lambda c:g(c,'U')[:,[0,1,4]].sum(1)
def ci(t,d,z=''): m=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5;print('   %s %+.3f [%.3f, %.3f]%s (n%d)'%(t,m,m-e,m+e,z,len(d)))
C=('s','s-in.01','s-in.1','b','b-rand','b-in.1','b-in.1-same','b-v2','b-v2-in.1')
print('조건 | 단서 변형 0, 1, 2 담긴 수 (감각) | 단서 1개: 두 걸음, 무리 | 직후 % | 연결: 세포끼리, 나가는 것, 들어오는 것, 모두 | 감각 1개: 같은 자극 1·2·3틱 닮음, 다른 자극 3틱, 알아봄 % | 감각 2개: 1틱, 3틱, 알아봄 %')
for c in C: x=g(c,'G').mean(0);U=g(c,'U').mean(0);print('  %-12s %s | %.1f %.1f | %.1f | %.0f %.0f %.0f %.0f | %.3f %.3f %.3f %.3f %.1f | %.3f %.3f %.1f'%(c,' '.join('%.1f'%T(c,'S%d'%i).mean() for i in range(3)),T(c,'S1t').mean(),T(c,'C1').mean(),100*g(c,'I').mean(),U[0],U[1],U[4],L(c).mean(),x[0],x[1],x[2],x[6],100*x[8],x[10],x[12],100*x[18]))
print('겪은 횟수별 남은 기억 %, 단서 1개, 감각 (2-11, 12-31, 32-79, 80-)')
for c in ('s','b','b-in.1'): n=g(c,'n');x=g(c,'S1');print('  %-7s %s'%(c,' '.join('%.1f'%(100*x[(n>=a)&(n<b)].mean()) for a,b in ((2,12),(12,32),(32,80),(80,257)))))
print('판정');q='b-in.1'
ci('1a 첫 틱 닮음',S1(q)-S1('b'));ci('1b 알아봄',Y(q)-Y('b'),'%p');ci('2a 담긴 수, 단서 1개',T(q)-T('b'));ci('2b 담긴 수, 단서 2개',T(q,'S2')-T('b','S2'));ci('3 배움-무작위 세기',T(q)-T('b-rand'))
ci('4a 작은 회로 담긴 수',T('s-in.1')-T('s'));ci('4b 작은 회로 알아봄',Y('s-in.1')-Y('s'),'%p');ci('5 큰 회로 이득-작은 회로 이득',(T(q)-T('b'))-(T('s-in.01')-T('s')))
ci('6 단서 2개: 달라지며-똑같이 배움',T(q,'S2')-T('b-in.1-same','S2'));ci('7 배움 2개 바뀜',T('b-v2-in.1')-T('b-v2'));ci('8a 세포끼리 연결',W(q)-W('b'));ci('8b 모든 연결',L(q)-L('b'))
print('보조');ci('작은 회로 .01 담긴 수',T('s-in.01')-T('s'));ci('세포만 늘림: 큰-작은',T('b')-T('s'));ci('큰 회로 배움-작은 회로',T(q)-T('s'));ci('모든 연결: 큰 회로 배움-작은 회로',L(q)-L('s'));ci('단서 1개: 달라지며-똑같이 배움',T(q)-T('b-in.1-same'))
with open('cases.csv','w',newline='') as o:
    w=csv.writer(o,lineterminator='\n');w.writerow(['config','seed','times','just_after','connections','similarity','sense_cue0','sense_cue1','sense_cue2','sense_two1','group_cue1']);w.writerows(A)
