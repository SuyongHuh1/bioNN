import csv,math
from collections import defaultdict
D=defaultdict(dict)
for r in csv.DictReader(open('cases.csv')):D[r['circuit'],int(r['jitter']),int(r['distractors']),int(r['gap']),int(r['blank'])][r['seed']]=(100*float(r['correct']),100*float(r['silent']),int(r['burst']))
def ci(x):
    n=len(x);a=sum(x)/n;s=4.5*math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return '%.1f [%.1f, %.1f]'%(a,a-s,a+s)
T={(0,0,7,0):'기준: A 뒤 7틱에 B',(1,0,7,0):'B가 매번 앞뒤 1틱 흔들림',(2,0,7,0):'앞뒤 2틱',(4,0,7,0):'앞뒤 4틱',(0,0,10,0):'간격 10틱',(0,0,14,0):'간격 14틱',(0,0,18,0):'간격 18틱',(0,1,4,1):'간격 8틱 (비움)',(0,1,4,0):'간격 8틱, 방해 자극 1',(0,2,4,1):'간격 12틱 (비움)',(0,2,4,0):'간격 12틱, 방해 자극 2'}
print('xor, A 넷 x B 둘, 조합당 240번, 시드 24. 맞힌 % 평균 [±4.5 표준오차], 침묵 %. 침묵과 동률은 틀린 것. 찍으면 50')
for k,n in T.items():
    print(f'{n:20s}',' | '.join(f"{c} {ci([v[0] for v in D[(c,)+k].values()])} 침묵 {sum(v[1] for v in D[(c,)+k].values())/len(D[(c,)+k]):.0f} 폭주 {sum(v[2] for v in D[(c,)+k].values())}" for c in('base','simple')))
for c in('base','simple'):
    for a,b,n in(((4,0,7,0),(0,0,7,0),'4틱 흔들림-기준'),((0,1,4,0),(0,1,4,1),'방해 1-비움'),((0,2,4,0),(0,2,4,1),'방해 2-비움')):
        p,q=D[(c,)+a],D[(c,)+b];print(c,n,ci([p[s][0]-q[s][0] for s in p]))
