import pandas as pd
D,B,S=[pd.read_csv(f+'.csv') for f in('delay','restore','store')]
print(D[D.delay>=0].pivot_table(index=['fill','rule'],columns='delay',values='two',sort=False).round(1).to_string());print(B.pivot_table(index='restored',columns=['fill','delay'],values='two',sort=False).round(1).to_string())
print(S.groupby(['task','order','rule'],sort=False).mean(numeric_only=True).drop(columns='seed').round(1).to_string())
P=D.set_index(['rule','fill','delay','seed']).two.sort_index();R=B.set_index(['restored','fill','delay','seed']).two.sort_index();Q=S.set_index(['task','order','rule','seed']).sort_index()
def ci(x):x=x.values;s=x.std(ddof=1)/len(x)**.5;return f'{x.mean():+.2f} [{x.mean()-3.5*s:+.2f}, {x.mean()+3.5*s:+.2f}]'
C=[(t,o) for t in('part64','ctx64') for o in('blocked','mixed')]
def q(a,m='ctx_stored',b='base'):return {f'{t} {o}':ci(Q.loc[(t,o,a)][m]-Q.loc[(t,o,b)][m]) for t,o in C}
r=lambda a,b:ci(R.loc[(a,'only',1024)]-R.loc[(b,'only',1024)]);p=lambda a,f,d:ci(P.loc[(a,f,d)]-P.loc[('base',f,d)])
print('1',r('inputs','none'),'|',r('inputs','cells'));print('2',q('yield'));print('3 1024',p('guard','usual',1024),q('guard'));print('4',q('few4'));print('5',p('few4','only',512),p('few4','only',1024));print('6',q('few4','links'))
print('7 recognized',q('few4','recognized'),'novel',q('few4','novel'));print('8',q('cells1024'));print('9',q('few4-mild',b='few4'))
print('보조 few6',q('few6'),'recognized',q('few6','recognized'));print('few4 one_cue1',q('few4','one_cue1'),'one_cue2',q('few4','one_cue2'),'recognized2',q('few4','recognized2'));print('few4-cells1024',q('few4',b='cells1024'),'| usual 1024 few4',p('few4','usual',1024),'cells1024',p('cells1024','usual',1024),'yield',p('yield','usual',1024));print('base 뒤절반-앞절반',{f'{t} {o}':ci(Q.loc[(t,o,'base')].last_half-Q.loc[(t,o,'base')].first_half) for t,o in C})
