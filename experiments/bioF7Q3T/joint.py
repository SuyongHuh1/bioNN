"""사후 탐색. 정상 답변 중 A와 B 단독 순열에서는 살아남고 결합에서 사라진 수."""
import csv,statistics as st,math
rows={(r['seed'],r['arm']):r for r in csv.DictReader(open('cases.csv'))}
seeds=sorted(set(s for s,a in rows))
assert len(seeds)==12
def ci(x):
    m=st.mean(x);h=4.5*st.stdev(x)/math.sqrt(len(x))
    return f'{m:.2f} [{m-h:.2f}, {m+h:.2f}]'
print('# 사후 탐색 · 두 경로를 함께 바꿨을 때\n')
print('정답률의 추가 손실은 A 단독 + B 단독 − 원형 − 동시 순열이다. 정답이던 시험 중 두 단독 순열 모두에서 맞혔으나 동시 순열에서만 놓친 수도 센다. 반복을 독립 시드로 취급하지 않는다.\n')
for w in ('normal','wide'):
    v=[]; lost=[];sil=[];tie=[];wrong=[];orig=[]
    for s in seeds:
        x=[rows[s,a][w] for a in ('edge','A','B','AB')]
        assert all(len(z)==80 for z in x)
        a,b,c,d=[z.count('1') for z in x]
        v.append((b+c-a-d)*1.25)
        z=[t for p,q,r,t in zip(*x) if p==q==r=='1' and t!='1']
        orig.append(a);lost.append(len(z));sil.append(z.count('s'));tie.append(z.count('t'));wrong.append(z.count('0'))
    print('-',w,'추가 손실 %p',ci(v),'원형 정답',sum(orig),'중 결합에서만 잃은 수',sum(lost),'(침묵, 동률, 오답)',sum(sil),sum(tie),sum(wrong))
print('\n정확도에는 문턱과 상한이 있고 두 경로를 섞으면 바꾼 연결 수도 늘어난다. 이 차이로 동시 학습이 필요하다고 추론할 수 없다. A와 B는 각각 입력 무리에서 결과로 가는 시간 배치를 바꾸는 시험 개입이다.')
