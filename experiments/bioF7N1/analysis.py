import csv,sys,math
from collections import defaultdict
V=defaultdict(lambda:defaultdict(list));C=defaultdict(list)
for r in csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'cases.csv')):
    k=(r['world'],r['arm'],r['part'],int(r['limit']))
    for c in 'ab':V[k+(c,)][r['seed']].append(100*float(r[c]))
    if r['limit']=='256':C[r['world'],r['arm']].append([int(r[c]) for c in('same','same_links','meet','meet_links','sure')])
P=lambda w,a,p,c,l=256:{s:sum(v)/len(v) for s,v in V[w,a,p,l,c].items()}
def ci(x):
    x=list(x);n=len(x);a=sum(x)/n;s=math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return a,a-4.5*s,a+4.5*s
def out(n,t,x,z,low=0):
    c=ci(x);y=c[2]<z if low else c[1]>z;w=c[1]>z if low else c[2]<z;print(f'{n} {t}: {c[0]:+.1f} [{c[1]:+.1f}, {c[2]:+.1f}]','지지' if y else '기각' if w else '미결')
D=lambda x,y:[x[s]-y[s] for s in x]
print('통째로 맞힌 비율 (%). a: 겪은 것 또는 다음 한 장면, b: 처음 보는 조합 또는 혼자 끝까지')
for w,a,p,l,c in sorted(V):
    if c=='a' and l in(64,256):
        m=[x for v in V[w,a,p,l,c].values() for x in v];print(f'{w:6s} {a:5s} {p:6s} {l:3d}회 {sum(m)/len(m):6.1f}',f"{sum(P(w,a,p,'b',l).values())/len(P(w,a,p,'b',l)):6.1f}",f'만점(a) {sum(x>99.99 for x in m)}/{len(m)}')
print('드는 것 (256회 평균): 알아보는 세포, 그 연결, 만남 세포, 그 연결, 믿을 만한 만남 세포')
for k,v in C.items():print(f'{k[0]:6s} {k[1]:5s}',*(f'{sum(x)/len(x):6.0f}' for x in zip(*v)))
print('판정 (시드 평균 또는 시드 짝차 ±4.5 표준오차, %p)')
out(1,'xor 처음 봄, 나눔 (>75)',P('xor','split','all','b').values(),75)
out(2,'xor 처음 봄, 나눔 - 외우기만 (>50)',D(P('xor','split','all','b'),P('xor','memo','all','b')),50)
out(3,'two 처음 봄 64회, 나눔 (>85)',P('two','split','all','b',64).values(),85)
out(3,'three 처음 봄 64회, 나눔 (>85)',P('three','split','all','b',64).values(),85)
out(4,'차례로 배운 뒤 첫 묶음, 나눔 (>60)',P('seq','split','block1','a').values(),60)
out(5,'차례로 배운 뒤 첫 묶음, 나눔 - 나누지 않음 (>10)',D(P('seq','split','block1','a'),P('seq','one','block1','a')),10)
out(6,'구간 24 외우기, 나눔 - 나누지 않음 (<0)',D(P('gap','split','all','a'),P('gap','one','all','a')),0,1)
out(7,'두 단계 처음 봄, 떠올린 중간 (>70)',P('step','split','own','b').values(),70)
out(8,'두 단계 처음 봄, 떠올린 중간 - 중간을 못 본 회로 (>0)',D(P('step','split','own','b'),P('hidden','split','none','b')),0)
out(9,'두 단계 처음 봄, 틀린 중간 (<10)',P('step','split','wrong','b').values(),10,1)
out(10,'과정 8개 x 8장면 혼자 끝까지 (>90)',P('proc8','split','proc','b').values(),90)
out(11,'과정 24개 x 16장면 혼자 끝까지 (<20)',P('proc24','split','proc','b').values(),20,1)
