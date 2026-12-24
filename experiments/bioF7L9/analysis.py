import json,pandas as pd
K=json.load(open('arms.json'));A=pd.read_csv('receiver.csv');M=pd.read_csv('memory.csv')
A=A[[K['use'][s]==r for s,r in zip(A.signal,A.rate)]];F=A[A.examples==2048]
print(F.groupby(['later','signal'],sort=False)[['learned','unseen','two_step','both','goal']].mean().round(1).to_string());print(A[A.later==0].pivot_table(index='signal',columns='examples',values='unseen',sort=False).round(1).to_string());print(M.groupby('later').mean().drop(columns='seed').round(1).to_string())
P=F.set_index(['later','signal','seed']).sort_index();Q=M.set_index(['later','seed']).sort_index()
def ci(x):x=x.values;s=x.std(ddof=1)/len(x)**.5;return f'{x.mean():+.2f} [{x.mean()-3.5*s:+.2f}, {x.mean()+3.5*s:+.2f}]'
g=lambda s,m,l=0:P.loc[(l,s)][m]
print('1',ci(g('cells','unseen')-12.5),ci(g('next-cells','unseen')-12.5),'learned',ci(g('cells','learned')-12.5));print('2',ci(g('answer','unseen')-g('cells','unseen')));print('3',{m:ci(g('next-in-turn',m)-g('answer',m)) for m in('unseen','two_step')})
print('4',{m:ci(g('next-in-turn',m)-g('answer-twice',m)) for m in('both','goal')});print('5',ci(g('next-mixed','unseen')-g('next-in-turn','unseen')),ci(g('next-mixed','both')-g('next-in-turn','both')))
print('6',{l:(ci(Q.loc[l].known-50),ci(Q.loc[l].right-50)) for l in(0,1)});print('7',{m:ci(g('next-in-turn',m,1)-g('answer-twice',m,1)) for m in('unseen','goal')})
print('보조 나중에 더 배운 뒤 줄어든 양',{s:ci(g(s,'unseen',1)-g(s,'unseen',0)) for s in('answer','next-in-turn')},'cells learned',ci(g('cells','learned',1)-g('cells','learned')),'메모리 첫 후보',ci(Q.loc[1].first_ok-Q.loc[0].first_ok));print('answer-twice - answer',{m:ci(g('answer-twice',m)-g('answer',m)) for m in('both','goal')},'shuffled',ci(g('shuffled','unseen')-12.5))
