from analysis import read
x=read('main').query("home==1 and end==22")
a=read('aux').query("home==1 and end==22")
assert len(x)==len(a)
print('AUX')
r=a.groupby('mode')[['lambda','acc','perfect','noise','errors','edits','zero','multi','changed','gain','loss']].mean()
r['rate']=r.edits/r.errors
print(r.round(4).to_string())
b=x.groupby(['seed','mode']).acc.mean().unstack()
c=a.groupby(['seed','mode']).acc.mean().unstack()
for i,j in [(2,0),(3,1)]:
 v=b[i]-c[j]
 print('method vs fixed same lambda',i,round(v.mean(),3),round(v.sem()*1.96,3))
