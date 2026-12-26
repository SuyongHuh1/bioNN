import csv,json
from collections import defaultdict
from statistics import mean,stdev
K=json.load(open('arms.json'));S=range(K['seeds'][0],K['seeds'][1]+1);C=list(K['circuits']);D=defaultdict(float);Z=defaultdict(float);ks={}
for r in csv.DictReader(open('cases.csv')):k=(r['circuit'],r['task'],r['part'],int(r['seed']));D[k]=100*float(r['correct']);Z[k]=100*float(r['silent']);ks[r['task'],r['part']]=1
V=lambda c,t,p='seen':[D[c,t,p,s] for s in S];sub=lambda a,b:[x-y for x,y in zip(a,b)]
print(f'시드 {len(S)}개, 맞힌 %(침묵 %)\n'+' '*16+''.join(f'{c:>14s}' for c in C))
for t,p in ks:
    if p in('burst','seen','new','path','fwd','rev','order','gap','length','step1','step3','step6'):print(f'{t+" "+p:16s}'+''.join('%14s'%('%.0f(%.0f)'%(mean(V(c,t,p)),mean(Z[c,t,p,s] for s in S))) for c in C))
print('\n판정 (평균이나 짝차 ±4.5 표준오차)')
def J(n,v,op,t):m=mean(v);h=4.5*stdev(v)/len(v)**.5;l,u=m-h,m+h;r='지지' if (l>t if op=='>' else u<t) else '기각' if (u<=t if op=='>' else l>=t) else '미결';print(f'{r} | {n} {op} {t} | {m:.1f} [{l:.1f}, {u:.1f}]')
d=lambda a,b,t,p='seen':sub(V(a,t,p),V(b,t,p));A=lambda c,p:[mean(D[c,f'g{g}',p,s] for g in K['gaps']) for s in S]
J('1 32틱 늦춤 relay',V('relay','late32'),'>',60);J('1 24틱 relay-S3',d('relay','S3','late24'),'>',15);J('1 16틱 relay-S3',d('relay','S3','late16'),'>',10)
J('2 미리 이어야 함: 32틱 relay-unwired',d('relay','unwired','late32'),'>',30)
J('3 한 번뿐: 48틱 relay',V('relay','late48'),'<',60)
J('4 가지는 보태지 않음: 32틱 branch-relay',d('relay_branch','relay','late32'),'<',10);J('4 배우는 시간은 보태지 않음: 32틱 delay-relay',d('relay_delay','relay','late32'),'<',10);J('4 길이 구별 branch-relay',d('relay_branch','relay','time','length'),'<',10);J('4 길이 구별 delay-relay',d('relay_delay','relay','time','length'),'<',10)
J('5 잃지 않음: 처음 보는 조합 relay-S3',sub(A('relay','new'),A('S3','new')),'>',-15);J('5 잃지 않음: 길 찾기 relay-S3',sub(A('relay','path'),A('S3','path')),'>',-15)
