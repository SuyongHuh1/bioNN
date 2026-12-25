import csv,sys,math
from collections import defaultdict
pre=sys.argv[1] if len(sys.argv)>1 else ''
def ci(x):
    n=len(x);a=sum(x)/n;s=math.sqrt(sum((q-a)**2 for q in x)/max(n-1,1)/n);return a,a-4.5*s,a+4.5*s
def out(n,t,x,z=0,up=True):
    c=ci(list(x));ok,no=(c[1]>z,c[2]<z) if up else (c[2]<z,c[1]>z);print(f'{n} {t}: {c[0]:+.1f} [{c[1]:+.1f}, {c[2]:+.1f}]','' if n=='-' else '지지' if ok else '기각' if no else '미결')
def load(f,cols):
    V=defaultdict(lambda:defaultdict(list))
    for r in csv.DictReader(open(pre+f)):
        if r['limit']=='4096':
            for c in cols:V[r['world'],r['arm'],c][r['seed']].append(float(r[c]))
    return {k:{s:sum(v)/len(v) for s,v in d.items()} for k,d in V.items()}
W=['seen_whole','seen_lines','new_whole','new_lines'];G=['apart_combo','apart_pure','apart_active','meet_combo','meet_pure','meet_active','mean_lines'];S=load('cases.csv',W+['edits']);M=load('mix.csv',G);av=lambda d:sum(d.values())/len(d)
A={'halves':('apart','lines','together','apart_read','apart_meet'),'xor':('apart','lines','together')}
print('4096회 (%): 겪은 조합 통째, 줄 / 처음 보는 조합 통째, 줄 | 줄마다 평균만 말하기(처음 보는 줄)')
for w in A:
    for a in A[w]:print(f'{w:6s} {a:10s}',' '.join(f'{100*av(S[w,a,c]):6.1f}' for c in W),f"| {100*av(M[w,a,'mean_lines']):5.1f} 수정 {av(S[w,a,'edits']):.0f}")
print('안쪽: 앞 두 무리의 조합 고유 몫 %, 한 자극만 따르는 세포, 켜짐이 달라지는 세포 / 만나는 무리의 같은 값')
for w in A:
    for a in A[w]:print(f'{w:6s} {a:10s}',' '.join(f'{av(M[w,a,c]):6.1f}' for c in G[:6]))
P=lambda w,a,c:{s:100*v for s,v in S[w,a,c].items()}
D=lambda w,a,b,c:[P(w,a,c)[s]-P(w,b,c)[s] for s in P(w,a,c)]
print('판정 (4096회, 시드 짝차 평균 ±4.5 표준오차, %p)')
out(1,'halves 처음 보는 조합: 자극별 - 줄별 (>50)',D('halves','apart','lines','new_whole'),50)
out(2,'halves 처음 보는 조합: 자극별 (>80)',P('halves','apart','new_whole').values(),80)
out(3,'halves 겪은 조합: 자극별 - 나누지 않음 (>-8)',D('halves','apart','together','seen_whole'),-8)
out(4,'halves 처음 보는 조합: 모두에서 읽음 - 만나는 무리만 읽음 (>40)',D('halves','apart','apart_meet','new_whole'),40)
out(5,'xor 처음 보는 조합: 자극별 (<75)',P('xor','apart','new_whole').values(),75,False)
print('보조')
out('-','halves 처음 보는 조합: 자극별 - 안쪽을 고치지 않음',D('halves','apart','apart_read','new_whole'))
out('-','halves 겪은 조합: 자극별 - 안쪽을 고치지 않음',D('halves','apart','apart_read','seen_whole'))
out('-','halves 처음 보는 조합: 줄별 - 나누지 않음',D('halves','lines','together','new_whole'))
out('-','xor 겪은 조합: 자극별 - 나누지 않음',D('xor','apart','together','seen_whole'))
out('-','xor 처음 보는 조합: 자극별 - 나누지 않음',D('xor','apart','together','new_whole'))
