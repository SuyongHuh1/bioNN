import pandas as pd
d=pd.concat([pd.read_csv(f"exclude{i}.csv") for i in range(8)])
assert len(d)==40960 and not d.duplicated(['seed','gap','phase','feature']).any()
cols=list(d.columns[4:])
assert d[cols].min().min()>=0 and d[cols].max().max()<=1
d[cols]*=100
def val(x):return f'{x.mean():.3f}±{1.96*x.sem():.3f}'
for new in (True,False):
 for gap in (0,8):
  for ph in (-1,0,1):
   a=d[(d.seed.ge(14000)==new)&(d.gap==gap)&((d.phase==ph)|(ph==-1))].groupby(['feature','seed'])[cols].mean()
   print('new',new,'gap',gap,'phase',ph,*cols,'deltaDrop deltaTransferDrop')
   for k,b in a.groupby(level=0):
    v=b.loc[k]-a.loc['X']
    print(k,*[round(c,3) for c in b.mean()],val(v['drop']),val(v.transferDrop))
