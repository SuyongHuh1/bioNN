import csv,glob
import numpy as np
R={};A=[]
for f in sorted(glob.glob('raw/*.csv')):
    c,u=f.split('/')[1][:-4].rsplit('_',1);d={l.split(',')[0]:l.strip().split(',')[2:] for l in open(f)};r={'u':int(u),'n':[int(x) for x in d['N']],'I':[float(x) for x in d['I']],'U':[float(x) for x in d['U']],'G':[float(x) for k in '12' for x in d['G'+k]]}
    for k in 'SC':
        for i in '012': r[k+i],r[k+i+'t']=zip(*[[float(y) for y in x.split('/')] for x in d[k+i]])
    R.setdefault(c,[]).append(r);A.append([c,u]+[' '.join('%g'%x for x in r[k]) for k in ('n','I','U','G','S0','S1','S2','S1t','C1')])
g=lambda c,k:np.array([r[k] for r in sorted(R[c],key=lambda r:r['u'])],float);T=lambda c,k='S1':g(c,k).sum(1);S3=lambda c:g(c,'G')[:,2];Y=lambda c:100*g(c,'G')[:,8]
def ci(t,d,z=''): m=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5;print('   %s %+.3f [%.3f, %.3f]%s (n%d)'%(t,m,m-e,m+e,z,len(d)))
C=('base-same','base','weak','decay','rest','rest-weak','rest-decay','rest-rise','wide','wide-even','wide-restdecay','wide-even-restdecay')
print('조건 | 단서 변형 0, 1, 2 담긴 수 (감각) | 단서 1개: 두 걸음, 무리 | 직후 % | 남은 연결, 고친 횟수(천) | 단서 1개: 같은 자극 1·2·3틱 닮음, 다른 자극 3틱, 알아봄 %')
for c in C: x=g(c,'G').mean(0);print('  %-20s %s | %.1f %.1f | %.1f | %.0f %.0f | %.3f %.3f %.3f %.3f %.1f'%(c,' '.join('%.1f'%T(c,'S%d'%i).mean() for i in range(3)),T(c,'S1t').mean(),T(c,'C1').mean(),100*g(c,'I').mean(),g(c,'U')[:,0].mean(),g(c,'U')[:,2].mean()/1000,x[0],x[1],x[2],x[6],100*x[8]))
print('판정');b='base'
ci('1a 감쇠-고른 약함',T('rest-decay')-T('rest-weak'));ci('1b 감쇠-거꾸로',T('rest-decay')-T('rest-rise'));ci('2a 3틱째 닮음: 감쇠-기준 힘',S3('rest-decay')-S3('rest'));ci('2b 알아봄: 감쇠-기준 힘',Y('rest-decay')-Y('rest'),'%p')
ci('3a 둘 다 줄임-기준',T('rest-weak')-T(b));ci('3b 둘 다 줄임-피로만',T('rest-weak')-T('rest'));ci('3c 둘 다 줄임-힘만',T('rest-weak')-T('weak'))
ci('4a 넓게-기준',T('wide')-T(b));ci('4b 알아봄: 넓게-기준',Y('wide')-Y(b),'%p');ci('5a 넓게 같은 자리-기준',T('wide-even')-T(b));ci('5b 알아봄: 넓게 같은 자리-기준',Y('wide-even')-Y(b),'%p')
ci('6a 함께-넓게만',T('wide-restdecay')-T('wide'));ci('6b 함께-시간만',T('wide-restdecay')-T('rest-decay'))
print('보조');ci('피로 그대로: 감쇠-기준',T('decay')-T(b));ci('감쇠·피로 줄임-기준',T('rest-decay')-T(b));ci('연결: 둘 다 줄임-기준',g('rest-weak','U')[:,0]-g(b,'U')[:,0]);ci('닮음 3틱: 넓게-기준',S3('wide')-S3(b));ci('넓게 같은 자리: 함께-기준',T('wide-even-restdecay')-T(b));ci('똑같이 배움-기준',T('base-same')-T(b));ci('똑같이 배움-함께',T('base-same')-T('wide-restdecay'))
with open('cases.csv','w',newline='') as o:
    w=csv.writer(o,lineterminator='\n');w.writerow(['config','seed','times','just_after','connections','similarity','sense_cue0','sense_cue1','sense_cue2','sense_two1','group_cue1']);w.writerows(A)
