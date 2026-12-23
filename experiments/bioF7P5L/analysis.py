import csv,glob
import numpy as np
R={};A=[]
for f in sorted(glob.glob('raw/*.csv')):
    c,u=f.split('/')[1][:-4].rsplit('_',1);d={l.split(',')[0]:l.strip().split(',') for l in open(f)}
    v=[[float(x) for x in a.split('/')] for a in d['S'][4:]];n=[int(x) for x in d['N'][2:]];i=[float(x) for x in d['I'][2:]];b=[int(x) for x in d['B'][2:]]
    R.setdefault(c,[]).append((int(u),[a[0] for a in v],[a[1] for a in v],n,i,b,[float(x) for x in d['Q'][2:]]))
    A.append([c,u]+[' '.join('%g'%x for x in q) for q in (n,i,[a[0] for a in v],[a[1] for a in v],b)])
R={c:[np.array(x) for x in zip(*sorted(r,key=lambda q:q[0]))] for c,r in R.items()}
def m(x,n,lo,hi):
    k=(n>=lo)&(n<hi);s=k.sum(1);return np.where(s>0,(x*k).sum(1)/np.maximum(s,1),np.nan)*100
keep=lambda c,lo,hi:m(R[c][1][:,:-8],R[c][3][:,:-8],lo,hi);new=lambda c,lo,hi,a=slice(-32,None):m(R[c][4][:,a],R[c][3][:,a],lo,hi)
tot=lambda c:R[c][1].sum(1);two=lambda c:R[c][2].sum(1);con=lambda c:R[c][5][:,8:].sum(1).astype(float)
def ci(t,d,z=''):
    d=d[~np.isnan(d)];a=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5;print('   %s %+.2f [%.2f, %.2f]%s (n%d)'%(t,a,a-e,a+e,z,len(d)))
F=(80,257);f=(2,12);W=((2,5),(5,12),(12,32),(32,80),F);n_=np.nanmean
print('조건 | 담긴 수, 두 걸음까지 | 겪은 횟수 2-4, 5-11, 12-31, 32-79, 80- 별 남은 기억 % | 마지막 32경험 직후: 스친, 중간, 자주 % | 남은 연결 수')
for c in [a+b for b in ('-sense','-group') for a in ('base','cellshare','moment','yield','nofade')]: print('  %-15s %.1f %.1f | %s | %s | %.0f'%(c,tot(c).mean(),two(c).mean(),' '.join('%.1f'%n_(keep(c,*w)) for w in W),' '.join('%.1f'%n_(new(c,*w)) for w in (f,(12,80),F)),con(c).mean()))
print('스친 일의 직후 기억, 경험 1-32, 33-64, 65-96, 97-128 %')
for c in ('base-sense','base-group','yield-sense','yield-group'): print('  %-12s %s'%(c,' '.join('%.1f'%n_(new(c,*f,slice(a,a+32))) for a in (0,32,64,96))))
print('오래가는 연결: 상위 1/4 세포의 몫 %, 세포당 수, 빈 세포');[print('  %-10s %.1f %.1f %.1f'%(c,100*R[c+'-group'][6][:,0].mean(),R[c+'-group'][6][:,1].mean(),R[c+'-group'][6][:,2].mean())) for c in ('base','cellshare','moment','yield')]
print('판정');S,G='base-sense','base-group'
ci('1a 담긴 수: 무리-감각',tot(G)-tot(S));ci('1b 두 걸음: 무리-감각',two(G)-two(S));ci('2a 스친 직후: 무리-감각',new(G,*f)-new(S,*f),'%p');ci('2b 스친 직후, 무리: 끝-처음',new(G,*f)-new(G,*f,slice(0,32)),'%p')
c='cellshare-group';ci('3a 평생 몫 스친 직후',new(c,*f)-new(G,*f),'%p');ci('3b 평생 몫 자주',keep(c,*F)-keep(G,*F),'%p')
c='moment-group';ci('4a 순간 몫 남은 연결',con(c)-con(G));ci('4b 순간 몫 담긴 수',tot(c)-tot(G))
c='yield-group';ci('5a 양보 스친 직후',new(c,*f)-new(G,*f),'%p');ci('5b 양보 두 걸음',two(c)-two(G));ci('5c 양보 자주',keep(c,*F)-keep(G,*F),'%p')
c='yield-sense';ci('6a 양보 감각 스친 직후',new(c,*f)-new(S,*f),'%p');ci('6b 양보 감각 두 걸음',two(c)-two(S))
print('보조');ci('양보 담긴 수, 무리',tot('yield-group')-tot(G));ci('양보 담긴 수, 감각',tot('yield-sense')-tot(S));ci('양보 남은 연결',con('yield-group')-con(G));ci('양보-풀리지 않음 두 걸음, 무리',two('yield-group')-two('nofade-group'));ci('평생 몫 남은 연결',con('cellshare-group')-con(G));ci('평생 몫 담긴 수',tot('cellshare-group')-tot(G));ci('순간 몫 스친 직후',new('moment-group',*f)-new(G,*f),'%p')
with open('cases.csv','w',newline='') as o:
    w=csv.writer(o,lineterminator='\n');w.writerow(['config','seed','times','just_after','one_step','two_step','slow_and_speed_counts']);w.writerows(A)
