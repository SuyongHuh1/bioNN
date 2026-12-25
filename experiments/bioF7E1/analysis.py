import csv,sys,math
from collections import defaultdict
R=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'cases.csv')));V=defaultdict(lambda:defaultdict(list));N=defaultdict(list)
for r in R:
    for c in('seen','new'):V[r['world'],r['arm'],int(r['limit']),r['part'],c][r['seed']].append(100*float(r[c]))
    if r['part']=='all':N[r['world'],r['arm'],int(r['limit'])].append([int(r[k]) for k in('same','same_links','meet','meet_links')])
P=lambda w,a,l,p='all',c='new':{s:sum(v)/len(v) for s,v in V[w,a,l,p,c].items()};av=lambda d:sum(d.values())/len(d)
def ci(x):
    n=len(x);a=sum(x)/n;s=math.sqrt(sum((q-a)**2 for q in x)/max(n-1,1)/n);return a,a-4.5*s,a+4.5*s
def out(n,t,x,z,up=1):
    c=ci(list(x));k=c if up else(-c[0],-c[2],-c[1]);z2=z if up else -z;print(f'{n} {t}: {c[0]:+.1f} [{c[1]:+.1f}, {c[2]:+.1f}]','' if n=='-' else '지지' if k[1]>z2 else '기각' if k[2]<z2 else '미결')
D=lambda p,q:[p[s]-q[s] for s in p]
print('겪은 조합 / 처음 보는 조합을 여덟 줄 통째로 맞힌 비율 (%). 뒤는 마지막의 알아보는 세포, 만남 세포, 연결 수')
for w,a in dict.fromkeys((r['world'],r['arm']) for r in R):
    L=sorted(l for x,b,l in N if(x,b)==(w,a));z=N[w,a,L[-1]];m=[sum(q[k] for q in z)/len(z) for k in range(4)]
    print(f'{w:8s}{a:6s}','  '.join(f"{l}회 {av(P(w,a,l,c='seen')):.1f}/{av(P(w,a,l)):.1f}" for l in L if l in(64,256,1024,4096)),f'| {m[0]:.0f} {m[2]:.0f} {m[1]+m[3]:.0f}')
if {'slow8','wait40'}<={r['world'] for r in R} and {'wide','memo'}<={r['arm'] for r in R}:
    print('판정 (처음 보는 조합, 시드 평균이나 짝차 ±4.5 표준오차, %p)')
    for w in('xor','both','two','three'):out(1,f'{w}, 256회 (>85)',P(w,'split',256).values(),85)
    out(2,'순서 자극 4, 1024회: split - memo (>50)',D(P('order4','split',1024),P('order4','memo',1024)),50)
    out(3,'순서 자극 8, 1024회 (>75)',P('order8','split',1024).values(),75)
    out(4,'1024회에서 자극 4 - 자극 12 (>15)',D(P('order4','split',1024),P('order12','split',1024)),15)
    out(5,'순서 자극 12, 4096회 (>70)',P('order12','split',4096).values(),70)
    out(6,'최근도 물음, 1024회 (>80)',P('recent6','split',1024).values(),80)
    out(7,'자극 수가 매번 다름, 1024회 (>65)',P('vary6','split',1024).values(),65)
    out(8,'첫 자극이 50틱 안, 사이 26틱 (>90)',P('wait26','split',1024).values(),90)
    out(9,'첫 자극이 50틱 밖, 사이 40틱 (<60)',P('wait40','split',1024).values(),60,0)
    out(10,'사이 40틱: 쓰는 시간 100틱 - 50틱 (>30)',D(P('wait40','wide',1024),P('wait40','split',1024)),30)
    out(11,'자극 8, 여섯 틱씩: 50틱 밖 (<50)',P('slow8','split',1024).values(),50,0)
    out(12,'자극 8, 여섯 틱씩: 100틱 - 50틱 (>25)',D(P('slow8','wide',1024),P('slow8','split',1024)),25)
    print('보조');out('-','사이 40틱, 겪은 조합',P('wait40','split',1024,c='seen').values(),0);out('-','사이 26틱 - 사이 40틱(100틱)',D(P('wait26','split',1024),P('wait40','wide',1024)),0)
