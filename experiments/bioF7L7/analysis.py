import pandas as pd
H=pd.read_csv('human.csv');S=pd.read_csv('store.csv')
print(H[H.delay>=0].pivot_table(index=['rule','review','gap'],columns='delay',values='two',sort=False).round(1).to_string());print(H[(H.review=='self')&(H.delay==0)].groupby(['rule','gap'],sort=False)[['ok1','ok2']].mean().round(1).to_string())
print(S.groupby(['task','order','rule'],sort=False).mean(numeric_only=True).drop(columns='seed').round(1).to_string())
P=H.set_index(['rule','review','gap','delay','seed']).two.sort_index();Q=S.set_index(['task','order','rule','seed']).ctx_stored.sort_index()
h=lambda r,v,g,d:P.loc[(r,v,g,d)]
q=lambda t,o,r:Q.loc[(t,o,r)]
def ci(x):x=x.values;s=x.std(ddof=1)/len(x)**.5;return f'{x.mean():+.2f} [{x.mean()-3.5*s:+.2f}, {x.mean()+3.5*s:+.2f}]'
g=lambda r,v,d,a=32,b=0:h(r,v,a,d)-h(r,v,b,d)
print('1 old',{d:ci(g('old','told',d)) for d in(0,128)});print('2 both',{d:ci(g('both','told',d)) for d in(0,256,512)});print('3 both 128-32',ci(g('both','told',256,128,32)))
print('4 both (64-16)',ci(g('both','told',512,64,16)-g('both','told',64,64,16)));print('5 slow',{d:ci(g('slow','told',d)) for d in(256,512)});print('6 self-told',ci(g('both','self',256)-g('both','told',256)))
print('7 slow-old none',{d:ci(h('slow','none',0,d)-h('old','none',0,d)) for d in(128,256)})
for t in('part64','ctx64'):print(t,'8 blocked both-old',ci(q(t,'blocked','both')-q(t,'blocked','old')),'| 9 mixed both-old',ci(q(t,'mixed','both')-q(t,'mixed','old')),'| 보조 slow-old blocked',ci(q(t,'blocked','slow')-q(t,'blocked','old')),'mixed',ci(q(t,'mixed','slow')-q(t,'mixed','old')),'mixed both-slow',ci(q(t,'mixed','both')-q(t,'mixed','slow')),'both mixed-blocked',ci(q(t,'mixed','both')-q(t,'blocked','both')),'old mixed-blocked',ci(q(t,'mixed','old')-q(t,'blocked','old')))
print('보조 both self',{d:ci(g('both','self',d)) for d in(0,256,512)},'gap',{d:ci(g('gap','told',d)) for d in(0,128,256)},'both 복습-없음',{d:ci(h('both','told',32,d)-h('both','none',0,d)) for d in(256,512)},'slow 몰아-both 띄움',{d:ci(h('slow','told',0,d)-h('both','told',32,d)) for d in(256,512)})
