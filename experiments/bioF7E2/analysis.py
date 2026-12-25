import csv,math,sys
from collections import defaultdict
R=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'cases.csv')));V=defaultdict(lambda:defaultdict(list));Z=defaultdict(list)
for r in R:
    if r['limit']!='256' or r['part'] in('up','low'):continue
    p='' if r['part'] in('all','proc') else r['part']
    if p in('block2','block3'):continue
    for c in 'ab':V[r['circuit'],r['world']+p,c][r['seed']].append(100*float(r[c]))
    x=r['rest'].split(',');Z[r['circuit'],r['world']].append([int(x[0]),int(x[-1])] if len(x)>8 else [int(x[2]),int(x[1])+int(x[3])])
P=lambda c,w,k:{s:sum(v)/len(v) for s,v in V[c,w,k].items()}
def ci(x):
    x=list(x);n=len(x);a=sum(x)/n;return a,4.5*math.sqrt(sum((q-a)**2 for q in x)/max(n-1,1)/n)
f=lambda x:'{:6.1f} ±{:4.1f}'.format(*ci(x))
def tab(t,cs,ws,base=None):
    print('\n'+t);print(f"{'':12s}"+''.join(f'{w+" "+k:>16s}' for w,k in ws))
    for c in cs:
        l=[]
        for w,k in ws:
            p=P(c,w,k);b=P(base,w,k) if base else None
            l.append(f'{"-":>16s}' if not p or(base and not b) else f'{f([p[s]-b[s] for s in p if s in b] if base else p.values()):>16s}')
        print(f'{c:12s}'+''.join(l))
print('256회, 통째로 맞힌 %. 시드 여덟의 평균 ±4.5 표준오차. a 겪은 것(proc8은 다음 한 장면), b 처음 보는 조합(proc8은 혼자 끝까지)')
A=[('mem','a'),('xor','a'),('both','a'),('seqblock1','a'),('seqblock4','a'),('proc8','a'),('proc8','b'),('xor','b'),('both','b')]
tab('1. 같은 시드(195000~195007)에서 N1, N2, N3',['N1','N2','N3'],A);tab('   N1에서의 변화',['N2','N3'],A,'N1')
E=[('e_'+w,k) for w in('xor','both','two','three','wait26','wait40','order4','recent6','vary6','order8') for k in 'ab']
for k in 'ab':
    e=[x for x in E if x[1]==k];tab(f'2. 시험지 F7-E1 (192000~192007), {"겪은 조합" if k=="a" else "처음 보는 조합"}',['N1x','N2','N3'],e)
T=['argmax_off','fine_race','one_race','real_inh','linear_time','tap_group','tap_cell','tap_any','cut','bare'];S=[('mem','a'),('xor','a'),('seqblock1','a'),('seqblock4','a'),('both','a'),('proc8','a'),('proc8','b')]
tab('3. N2에 남은 계산과 정해 준 배선을 하나씩 뺌',['N2']+T,S);tab('   N2에서의 변화',T,S,'N2')
tab('4. N3의 정해 준 값을 바꿈',['N2','N3','N3_hf3','N3_hf5','N3_gain1'],[('xor','a'),('xor','b'),('both','a'),('both','b')])
tab('   N3에서의 변화',['N3_hf3','N3_hf5','N3_gain1'],[('xor','a'),('xor','b'),('both','a'),('both','b')],'N3')
tab('   시험지, N1에서의 변화 (겪은 조합)',['N2','N3'],[x for x in E if x[1]=='a'],'N1x');tab('   시험지, N1에서의 변화 (처음 보는 조합)',['N2','N3'],[x for x in E if x[1]=='b'],'N1x')
print('\n5. 크기: 쓰인 만남 세포, 세기 0.6 이상으로 굳은 들어오는 연결 (N1은 만남 세포, 모든 연결)')
for c in('N1','N2','N3'):print(c,{w:tuple(round(sum(q[i] for q in Z[c,w])/len(Z[c,w])) for i in(0,1)) for w in('mem','xor','both','seq','proc8') if Z[c,w]})
