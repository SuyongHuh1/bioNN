import csv,glob
import numpy as np
R={};A=[]
for f in sorted(glob.glob('raw/*.csv')):
    c,u=f.split('/')[1][:-4].rsplit('_',1);d={l.split(',')[0]:l.strip().split(',')[2:] for l in open(f)};r={'u':int(u),'n':[int(x) for x in d['N']],'U':[float(x) for x in d['U']],'G':[float(x) for x in d.get('G',[])]}
    for q in range(4):
        if 'S%d'%q in d: r['o%d'%q],r['t%d'%q]=zip(*[[float(y) for y in x.split('/')] for x in d['S%d'%q]]);r['i%d'%q]=[float(x) for x in d['I%d'%q]]
    R.setdefault(c,[]).append(r);A.append([c,u]+[' '.join('%g'%x for x in r.get(k,())) for k in ('n','U','G','o0','t0','i0','o1','t1','i1','o2','t2','i2','o3','t3','i3')])
g=lambda c,k:np.array([r[k] for r in sorted(R[c],key=lambda r:r['u'])],float);tot=lambda c,q:g(c,'o%d'%q).sum(1);two=lambda c,q:g(c,'t%d'%q).sum(1)
def keep(c,q,lo,hi):
    n=g(c,'n')[:,:-8];x=g(c,'o%d'%q)[:,:-8];m=(n>=lo)&(n<hi);k=m.sum(1);return 100*np.nanmean(np.where(k>0,(x*m).sum(1)/np.maximum(k,1),np.nan))
def ci(t,d,z=''): m=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5;print('   %s %+.3f [%.3f, %.3f]%s (n%d)'%(t,m,m-e,m+e,z,len(d)))
nm=('A→감각','A무리','B→감각','B무리')
print('조건, 읽는 자리 | 담긴 수, 두 걸음까지 | 겪은 횟수 12-31, 32-79, 80- 별 남은 기억 %')
for c in ('many-two','many-one1024','v0-one','v1-two','v1-twolink','v1-gain3','v1-one1024','v2-two','v2-gain3','v2-one1024'):
    print('  %-13s 연결: A끼리 %.0f, A→감각 %.0f, A→B %.0f, B→감각 %.0f, B끼리 %.0f'%((c,)+tuple(g(c,'U').mean(0))))
    for q in range(4):
        if 'o%d'%q in R[c][0]: print('      %-7s %.1f %.1f | %.1f %.1f %.1f'%(nm[q],tot(c,q).mean(),two(c,q).mean(),*[keep(c,q,*w) for w in ((12,32),(32,80),(80,257))]))
print('닮음: A 같은 자극, 다른 자극, B 같은 자극, 다른 자극 | 알아봄: 감각, A, B')
for c in ('v1-two','v1-twolink','v1-gain3','v1-one1024','v2-two','v2-gain3','v2-one1024'): print('  %-11s %s'%(c,' '.join('%.3f'%x for x in g(c,'G').mean(0))))
ga=lambda c,q:g(c,'G')[:,2*q]-g(c,'G')[:,2*q+1]
print('판정');ci('1a 담긴 수: B→감각-A→감각',tot('many-two',2)-tot('many-two',0));ci('1b 담긴 수: B→감각-세포 1024',tot('many-two',2)-tot('many-one1024',0));ci('2 담긴 수: 세포 1024-512',tot('many-one1024',0)-tot('many-two',0))
ci('3a 모임 1개: B-A',ga('v1-two',1)-ga('v1-two',0));ci('3b 모임 2개: B-A',ga('v2-two',1)-ga('v2-two',0));ci('4 알아봄: B-A',100*(g('v1-two','G')[:,6]-g('v1-two','G')[:,5]),'%p')
ci('5 담긴 수 1개: B→감각-A→감각',tot('v1-two',2)-tot('v1-two',0));ci('6 담긴 수 1개: B끼리 이음-A→감각',tot('v1-twolink',2)-tot('v1-twolink',0))
ci('7a 담긴 수: 1개 바뀜-안 바뀜',tot('v1-two',0)-tot('v0-one',0));ci('7b 연결: 1개 바뀜-2x안 바뀜',g('v1-two','U')[:,0]-2*g('v0-one','U')[:,0]);ci('8a 연결: 힘 3-5',g('v1-gain3','U')[:,0]-g('v1-two','U')[:,0]);ci('8b 담긴 수: 힘 3-5',tot('v1-gain3',0)-tot('v1-two',0))
print('보조');ci('담긴 수 1개: 세포 1024-512',tot('v1-one1024',0)-tot('v1-two',0));ci('담긴 수 2개: 세포 1024-512',tot('v2-one1024',0)-tot('v2-two',0));ci('담긴 수 2개: 힘 3-5',tot('v2-gain3',0)-tot('v2-two',0));ci('두 걸음 1개: 힘 3-5',two('v1-gain3',0)-two('v1-two',0));ci('담긴 수 2개: B→감각-A→감각',tot('v2-two',2)-tot('v2-two',0))
with open('cases.csv','w',newline='') as o:
    w=csv.writer(o,lineterminator='\n');w.writerow(['config','seed','times','connections','similarity','A_sense_one','A_sense_two','A_sense_after','A_group_one','A_group_two','A_group_after','B_sense_one','B_sense_two','B_sense_after','B_group_one','B_group_two','B_group_after']);w.writerows(A)
