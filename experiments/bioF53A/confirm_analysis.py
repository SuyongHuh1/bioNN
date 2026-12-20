from analysis import load
b=load('confirm/run')
assert b.groupby(['seed','type']).size().eq(20).all()
s=b.groupby('seed').size()
print(len(b),s[s<40])
b=b[b.seed.isin(s[s==40].index)]
print('seeds',b.seed.nunique())
print(b.groupby(['end','mode'])[['initpct','livepct','finalpct','solved','joint','proposals','random','gain','lost']].mean().round(4).to_string())
print(b.groupby(['end','mode'])[['gain','lost','joint']].sum())
print(b.groupby(['end','type','mode']).finalpct.mean().unstack())
x=b.groupby(['seed','mode','end']).finalpct.mean().unstack(['mode','end'])
for v in [x['D',22]-x[k,22] for k in ['A','M','P']]+[x['D',22]-50,x['D',22]-x['D',14],x['E',22]-x['D',22]]:
 print(round(v.mean(),3),round(2.64*v.sem(),3))
