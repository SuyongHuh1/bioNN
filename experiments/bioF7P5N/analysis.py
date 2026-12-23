import csv,glob
import numpy as np
R={};A=[]
for f in sorted(glob.glob('raw/*.csv')):
    c,u=f.split('/')[1][:-4].rsplit('_',1);d={l.split(',')[0]:l.strip().split(',')[2:] for l in open(f)};r={'u':int(u),'n':[int(x) for x in d['N']],'I':[float(x) for x in d['I']],'U':[float(x) for x in d['U']],'G':[float(x) for k in '12' for x in d['G'+k]]}
    for k in 'SC':
        for i in '012': r[k+i],r[k+i+'t']=zip(*[[float(y) for y in x.split('/')] for x in d[k+i]])
    R.setdefault(c,[]).append(r);A.append([c,u]+[' '.join('%g'%x for x in r[k]) for k in ('n','I','U','G','S0','S1','S2','S0t','S1t','S2t','C0','C1','C2')])
g=lambda b,v,k:np.array([r[k] for r in sorted(R['bx%s-learn%d'%(b,v)],key=lambda r:r['u'])],float);T=lambda b,v,k:g(b,v,k).sum(1)
def ci(t,d,z=''): m=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5;print('   %s %+.3f [%.3f, %.3f]%s (n%d)'%(t,m,m-e,m+e,z,len(d)))
Y='.03'
print('양보, 배움의 변형 | 단서 변형 0, 1, 2에서 담긴 수: 감각 / 두 걸음 / 무리 | 직후 % | 남은 연결, 고친 횟수(천)')
for b in (Y,'0'):
    for v in range(3): print('  %-4s %d | %s | %.1f | %.0f %.0f'%(b,v,' / '.join(' '.join('%.1f'%T(b,v,k%i).mean() for i in range(3)) for k in ('S%d','S%dt','C%d')),100*g(b,v,'I').mean(),g(b,v,'U')[:,0].mean(),g(b,v,'U')[:,2].mean()/1000))
print('겪은 횟수별 남은 기억 %, 단서 그대로, 감각 (2-11, 12-31, 32-79, 80-)')
for v in range(3):
    n=g(Y,v,'n');x=g(Y,v,'S0');print('  배움 %d: %s'%(v,' '.join('%.1f'%(100*x[(n>=a)&(n<b)].mean()) for a,b in ((2,12),(12,32),(32,80),(80,257)))))
print('감각 1개가 바뀔 때 틱별 닮음, 같은 자극 1·2·3틱 / 다른 자극 / 알아봄 %');[print('  배움 %d: %s / %s / %.1f'%(v,' '.join('%.3f'%x for x in g(Y,v,'G').mean(0)[:3]),' '.join('%.3f'%x for x in g(Y,v,'G').mean(0)[4:7]),100*g(Y,v,'G').mean(0)[8])) for v in range(3)]
print('판정');ci('1 단서만 1개',T(Y,0,'S1')-T(Y,0,'S0'));ci('2 배움만 1개',T(Y,1,'S0')-T(Y,0,'S0'));ci('3a 배움만-단서만 1개',T(Y,1,'S0')-T(Y,0,'S1'));ci('3b 배움만-단서만 2개',T(Y,2,'S0')-T(Y,0,'S2'))
ci('4 단서 1개: 달라지며 배움-똑같이 배움',T(Y,1,'S1')-T(Y,0,'S1'));ci('5 양보 있음-없음',T(Y,1,'S0')-T('0',1,'S0'));ci('6a 연결: 1개 바뀜-2x안 바뀜',g(Y,1,'U')[:,0]-2*g(Y,0,'U')[:,0]);ci('6b 고친 횟수 차이',100*(g(Y,1,'U')[:,2]/g(Y,0,'U')[:,2]-1),'%')
print('보조');ci('무리로 읽기: 배움만-단서만 1개',T(Y,1,'C0')-T(Y,0,'C1'));ci('단서 2개: 달라지며(2)-똑같이',T(Y,2,'S2')-T(Y,0,'S2'));ci('직후: 양보 있음-없음, 배움 1개',100*(g(Y,1,'I').mean(1)-g('0',1,'I').mean(1)),'%p');ci('두 걸음: 양보 있음-없음, 배움 1개',T(Y,1,'S0t')-T('0',1,'S0t'))
with open('cases.csv','w',newline='') as o:
    w=csv.writer(o,lineterminator='\n');w.writerow(['config','seed','times','just_after','connections','similarity','sense_cue0','sense_cue1','sense_cue2','sense_two0','sense_two1','sense_two2','group_cue0','group_cue1','group_cue2']);w.writerows(A)
