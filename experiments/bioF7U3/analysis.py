import csv,sys,math
from collections import defaultdict
pre=sys.argv[1] if len(sys.argv)>1 else ''
def ci(x):
    n=len(x);a=sum(x)/n;s=math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return a,a-4.5*s,a+4.5*s
def out(n,t,x,z=0,up=True):
    c=ci(list(x));ok,no=(c[1]>z,c[2]<z) if up else (c[2]<z,c[1]>z);print(f'{n} {t}: {c[0]:+.1f} [{c[1]:+.1f}, {c[2]:+.1f}]','' if n=='-' else '지지' if ok else '기각' if no else '미결')
def load(f,key,cols,ok=lambda r:True):
    V=defaultdict(lambda:defaultdict(list))
    for r in csv.DictReader(open(pre+f)):
        if ok(r):
            for c in cols:V[r['world'],r[key],c][r['seed']].append(float(r[c]))
    return {k:{s:sum(v)/len(v) for s,v in d.items()} for k,d in V.items()}
W=['seen_whole','seen_lines','new_whole','new_lines'];S=load('cases.csv','arm',W+['edits'],lambda r:r['limit']=='4096');R=load('reference.csv','method',W);A={**S,**R}
av=lambda d:sum(d.values())/len(d)
print('4096회 (%): 겪은 조합 통째, 줄 / 처음 보는 조합 통째, 줄')
for w in('xor','halves'):
    for a in('quiet','flipped','random','read','mean','backprop','backprop_shrink'):print(f'{w:6s} {a:15s}',' '.join(f'{100*av(A[w,a,c]):6.1f}' for c in W),f"수정 {av(S[w,a,'edits']):.0f}" if (w,a) in {(k[0],k[1]) for k in S} else '')
M={l:load('mix.csv','arm',['first','second','combo','pure','active'],lambda r,l=l:r['limit']==l) for l in('0','4096')}
print('안쪽 세포의 켜짐 (%): 첫 자극 몫, 둘째 자극 몫, 조합 고유 / 한 자극만 따르는 세포 수, 켜짐이 달라지는 세포 수')
for w in('xor','halves'):
    for l in('0','4096'):print(f'{w:6s} quiet {l:4s}회',' '.join(f'{av(M[l][w,"quiet",c]):6.2f}' for c in('first','second','combo','pure','active')))
P=lambda w,a,c:{s:100*v for s,v in A[w,a,c].items()}
D=lambda w,a,b,c:[P(w,a,c)[s]-P(w,b,c)[s] for s in P(w,a,c)]
print('판정 (4096회, 시드 평균 ±4.5 표준오차, %p)')
out(1,'xor 겪은 조합: quiet (>90)',P('xor','quiet','seen_whole').values(),90)
out(2,'xor 처음 보는 조합: quiet (<75)',P('xor','quiet','new_whole').values(),75,False)
out(3,'halves 처음 보는 조합의 줄: quiet - mean (<+10)',D('halves','quiet','mean','new_lines'),10,False)
out(4,'xor 처음 보는 조합: backprop_shrink (>75)',P('xor','backprop_shrink','new_whole').values(),75)
out(5,'xor 처음 보는 조합: backprop_shrink - backprop',D('xor','backprop_shrink','backprop','new_whole'))
for w in('xor','halves'):p=M['4096'];out(6,f'{w} 한 자극만 따르는 세포의 비율: quiet (<5)',[100*p[w,'quiet','pure'][s]/p[w,'quiet','active'][s] for s in p[w,'quiet','pure']],5,False)
print('보조')
for b in('random','flipped','read'):out('-',f'xor 처음 보는 조합: quiet - {b}',D('xor','quiet',b,'new_whole'));out('-',f'xor 겪은 조합: quiet - {b}',D('xor','quiet',b,'seen_whole'))
