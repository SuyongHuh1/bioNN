import csv,glob
import numpy as np
R={};A=[]
for f in sorted(glob.glob('raw/*.csv')):
    c,u=f.split('/')[1][:-4].rsplit('_',1);d={l.split(',')[0]:l.strip().split(',') for l in open(f)}
    v=[[float(x) for x in a.split('/')] for a in d['S'][4:]];n=[int(x) for x in d['N'][2:]];i=[float(x) for x in d['I'][2:]];b=[int(x) for x in d['B'][2:]]
    R.setdefault(c,[]).append((int(u),[a[0] for a in v],[a[1] for a in v],n,i,b,[int(x)+int(y) for x,y in zip(d['H'][2:],d['V'][2:])]))
    A.append([c,u]+[' '.join('%g'%x for x in q) for q in (n,i,[a[0] for a in v],[a[1] for a in v],b,R[c][-1][6])])
R={c:[np.array(x) for x in zip(*sorted(r,key=lambda q:q[0]))] for c,r in R.items()}
def cls(c,lo,hi):
    x,n=R[c][1][:,:-8],R[c][3][:,:-8];m=(n>=lo)&(n<hi);k=m.sum(1);return np.where(k>0,(x*m).sum(1)/np.maximum(k,1),np.nan)*100
tot=lambda c:R[c][1].sum(1);two=lambda c:R[c][2].sum(1);new=lambda c:R[c][4][:,-16:].mean(1)*100
zone=lambda c:100*R[c][5][:,8:]/R[c][5][:,8:].sum(1,keepdims=True);slow=lambda c:100*R[c][5][:,1]/np.maximum(1,R[c][5][:,:8].sum(1))
def ci(t,d,z=''):
    d=d[~np.isnan(d)];m=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5;print('   %s %+.2f [%.2f, %.2f]%s (n%d)'%(t,m,m-e,m+e,z,len(d)))
print('조건 | 담긴 수, 두 걸음까지 | 직후(뒤 16) %% | 겪은 횟수 2-4, 5-11, 12-31, 32-79, 80- 별 남은 기억 %% | 남은 연결 수 | 빠름·중간·거의 안 풀림 %%'.replace('%%','%'))
for c in ('fix-0','fix-.0001','fix-.02','alone-.3','alone-.5','cell-.2','cell-.3','wrongcell-.3','alone-nohold','cell-nohold','alone-equal','cell-equal','full-fix-0','full-alone','full-cell','few-fix-0','few-alone','few-cell'):
    with np.errstate(all='ignore'): b=[np.nanmean(cls(c,*q)) if (~np.isnan(cls(c,*q))).any() else float('nan') for q in ((2,5),(5,12),(12,32),(32,80),(80,257))]
    print('  %-13s %.1f %.1f | %.1f | %s | %.0f | %s'%(c,tot(c).mean(),two(c).mean(),new(c).mean(),' '.join('%.1f'%x for x in b),R[c][5][:,8:].sum(1).mean(),' '.join('%.1f'%x for x in zone(c).mean(0))))
print('덜 풀리는 배수 log2(1/(1-p))의 분포, 1칸씩 0~21과 그 위, 천분율')
for c in ('alone-.5','cell-.3','alone-equal','cell-equal','cell-nohold'): h=R[c][6].sum(0);h=np.append(h[:44].reshape(-1,2).sum(1),h[44]);print('  %-12s %s'%(c,' '.join('%.0f'%(1000*x/h.sum()) for x in h)))
print('직후 기억, 128경험의 앞 16과 뒤 16 %');[print('  %-10s %.1f %.1f'%(c,100*R[c][4][:,:16].mean(),new(c).mean())) for c in ('full-fix-0','full-alone','full-cell')]
print('느린 연결 가운데 스친 경험에서만 쓰인 것 %');[print('  %-10s %.2f'%(c,slow(c).mean())) for c in ('alone-.5','cell-.3','few-cell','full-cell')]
print('판정');F=(80,257);f=(2,12)
ci('1a 자주: 함께-고정 .0001',cls('cell-.3',*F)-cls('fix-.0001',*F),'%p');ci('1b 직후: 함께-고정 .0001',new('cell-.3')-new('fix-.0001'),'%p')
ci('2a 담긴 수: 함께-혼자',tot('cell-.3')-tot('alone-.5'));ci('2b 두 걸음: 함께-혼자',two('cell-.3')-two('alone-.5'));ci('3 자주: 제 세포-엉뚱한 세포',cls('cell-.3',*F)-cls('wrongcell-.3',*F),'%p')
for a,c in (('4a 함께','cell-.3'),('4b 혼자','alone-.5')): ci(a+' 스친',cls(c,*f),'%');ci(a+' 자주',cls(c,*F),'%')
ci('5a 중간 빠르기',zone('cell-.3')[:,1],'%');ci('5b 중간: 흩은 횟수-같은 횟수',zone('cell-.3')[:,1]-zone('cell-equal')[:,1],'%p')
ci('6a 자주: 함께-붙들지 않음',cls('cell-.3',*F)-cls('cell-nohold',*F),'%p');ci('6b 자주: 혼자-붙들지 않음',cls('alone-.5',*F)-cls('alone-nohold',*F),'%p')
ci('7 느린 연결 중 스친 것만',slow('cell-.3'),'%');ci('8 직후: 뒤 16-앞 16',new('full-cell')-100*R['full-cell'][4][:,:16].mean(1),'%p');ci('9 연결 96개: 함께-풀리지 않음',tot('few-cell')-tot('few-fix-0'))
print('보조');ci('담긴 수: 함께-풀리지 않음',tot('cell-.3')-tot('fix-0'));ci('두 걸음: 함께-풀리지 않음',two('cell-.3')-two('fix-0'));ci('자주: 함께-풀리지 않음',cls('cell-.3',*F)-cls('fix-0',*F),'%p');ci('직후: 함께-풀리지 않음',new('cell-.3')-new('fix-0'),'%p');ci('남은 연결: 함께-혼자',(R['cell-.3'][5][:,8:].sum(1)-R['alone-.5'][5][:,8:].sum(1)).astype(float));ci('직후: 함께-혼자',new('cell-.3')-new('alone-.5'),'%p')
with open('cases.csv','w',newline='') as o:
    w=csv.writer(o,lineterminator='\n');w.writerow(['config','seed','times','just_after','one_step','two_step','slow_and_speed_counts','speed_hist']);w.writerows(A)
