"""사후 진단. 배치식만으로 입력별 지연 도수와 위상 편차를 확인한다."""
from collections import Counter
import csv,statistics as st,math
print('# 사후 배치 진단\n')
for step in (1,37):
    d=[1+(i*step%580)%19 for i in range(384)]
    print('## 간격',step,'\n')
    for g in range(8):
        c=Counter(d[g*48:g*48+48])
        print('-',g,' '.join(str(c[i]) for i in range(1,20)))
    print()
r=list(csv.DictReader(open('cases.csv')))
def acc(a):return [v['normal'].count('1')*1.25 for v in r if v['arm']==a]
for a in ['cycle','cycleRnd','b1']:
    x=[u-v for u,v in zip(acc('cycle37'),acc(a))]
    m=st.mean(x);e=4.5*st.stdev(x)/math.sqrt(len(x))
    print('- cycle37 − %s 차이 %%p %.2f [%.2f, %.2f]'%(a,m,m-e,m+e))
