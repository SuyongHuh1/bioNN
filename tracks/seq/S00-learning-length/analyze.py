import numpy as np,os
D=[l.strip().split(',') for l in open(os.environ.get('RAW','raw')+'/out.csv')];pc=lambda x:bin(int(x)).count('1')*25
print('열: 시작, 순회 1,2,4,...,1024 (순회당 4회 제시). N 기존 규칙, W 같은 수의 위치 무작위, X 손실 거부 진단')
for a in 'NWX':
    M=np.array([[pc(x) for x in r[4:16]] for r in D if r[3]==a]);print(a,len(M),'정확도',M.mean(0).round(1),'만점%',(100*(M==100).mean(0)).round(1))
