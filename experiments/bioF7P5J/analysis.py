import csv,glob
import numpy as np
S={};A=[]
for f in sorted(glob.glob('raw/*.csv')):
    c=f.split('/')[1].rsplit('_',1)[0]
    for l in open(f):
        r=l.strip().split(',')
        if r[0]!='S' or r[3]!='0': continue
        v=[[float(x) for x in a.split('/')] for a in r[4:]] if '/' in l else [[float(x),0] for x in r[4:]]
        S.setdefault((c,int(r[2])),[]).append((int(r[1]),v));A.append([c,r[1],r[2]]+[' '.join('%g'%x[k] for x in v) for k in (0,1)])
S={k:np.array([v for _,v in sorted(a)]) for k,a in S.items()}
def ci(t,d,u=1,z=''):
    d=np.array(d)*u;m=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5;print('   %s %+.2f [%.2f, %.2f]%s (n%d)'%(t,m,m-e,m+e,z,len(d)))
one=lambda c,s:S[c,s][:,:,0];two=lambda c,s:S[c,s][:,:,1];tot=lambda c,s:one(c,s).sum(1)
print('네 경험 뒤 담긴 양 (0~4), 경험별 한 걸음 %')
for c in ('old-16','old-1024','new-16'): print('  %-9s 합 %.2f | %s | 경험 1 직후 %.1f%s'%(c,tot(c,3).mean(),' '.join('%.1f'%x for x in 100*one(c,3).mean(0)),100*one(c,0)[:,0].mean(),' | 두 걸음 %s'%' '.join('%.1f'%x for x in 100*two(c,3).mean(0)) if c=='new-16' else ''))
print('예순네 경험: 담긴 수 16·32·48·64개 뒤, 64개 뒤 두 걸음 | 얼마나 전 것인가(0·1·3·7·15·31·63)별 한 걸음 %')
C=['load-0','load-.00125','load-.0025','load-.005','load-.01','load-.02','load-spectrum','load-two','load-coupled','load-M256','load-M1024']
for c in C: x=one(c,63)[:,::-1];print('  %-14s %s, %.1f | %s'%(c,' '.join('%.1f'%tot(c,s).mean() for s in (15,31,47,63)),two(c,63).sum(1).mean(),' '.join('%.0f'%(100*x[:,i].mean()) for i in (0,1,3,7,15,31,63))))
print('백스물여덟 경험: 담긴 수, 마지막 네 경험 %, 첫 열여섯 %')
for c in ('full-0','full-.00125'): x=one(c,127);print('  %-12s %.1f %.1f %.1f'%(c,x.sum(1).mean(),100*x[:,-4:].mean(),100*x[:,:16].mean()))
I=np.arange(64)%8==0
print('자주 겪은 8개 평균 %, 그 가운데 첫째 %, 스친 56개 최근 셋 %, 그 앞 %, 합')
for c in ('often-0','often-.00125','often-coupled'): x=one(c,63);t=x[:,~I];print('  %-14s %.1f %.1f %.1f %.1f %.1f'%(c,100*x[:,I].mean(),100*x[:,0].mean(),100*t[:,-3:].mean(),100*t[:,:-3].mean(),x.sum(1).mean()))
print('열여섯 경험, 틀린 순서 섞임: 한 걸음 %, 두 걸음 %')
for c in ('bad-0','bad-.34'): print('  %-8s %.1f %.1f'%(c,100*one(c,15).mean(),100*two(c,15).mean()))
print('판정');ci('1a 새-기존, 같은 16번',tot('new-16',3)-tot('old-16',3));ci('1b 새 16번-기존 1024번',tot('new-16',3)-tot('old-1024',3))
L=['load-.02','load-.01','load-.005','load-.0025','load-.00125','load-0']
for a,b in zip(L,L[1:]): ci('2 %s-%s'%(b,a),tot(b,63)-tot(a,63))
ci('3 스펙트럼-가운데 빠르기',tot('load-spectrum',63)-tot('load-.0025',63));ci('4 자주 겪은 것: 묶은 스펙트럼-풀리지 않음',one('often-coupled',63)[:,I].mean(1)-one('often-0',63)[:,I].mean(1),100,'%p')
ci('5 넘칠 때 새것: 풀림-풀리지 않음',one('full-.00125',127)[:,-4:].mean(1)-one('full-0',127)[:,-4:].mean(1),100,'%p');ci('6a 세포 512-256',tot('load-0',63)-tot('load-M256',63));ci('6b 세포 1024-512',tot('load-M1024',63)-tot('load-0',63));ci('7 틀린 순서 34%-없음',one('bad-.34',15).mean(1)-one('bad-0',15).mean(1),100,'%p')
print('보조');ci('둘로 나눔-스펙트럼',tot('load-two',63)-tot('load-spectrum',63));ci('묶은 스펙트럼-풀림의 스펙트럼',tot('load-coupled',63)-tot('load-spectrum',63));ci('넘칠 때 담긴 수: 풀림-풀리지 않음',tot('full-.00125',127)-tot('full-0',127));ci('자주 겪은 것: 풀림 .00125-풀리지 않음',one('often-.00125',63)[:,I].mean(1)-one('often-0',63)[:,I].mean(1),100,'%p')
with open('cases.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['config','seed','stage','one_step','two_step']);w.writerows(A)
