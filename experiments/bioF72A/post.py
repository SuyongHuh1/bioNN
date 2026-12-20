# Post hoc: distinguish productive moves, collateral damage, and final cessation.
from pathlib import Path
import csv
import pandas as pd
from collections import defaultdict
import numpy as np
paths={};last={};rs=[];states={};obs=[]
for file in sorted(Path('raw').glob('*.csv')):
 for line in csv.reader(open(file)):
    t=line[0];s,ty,rev,k,h=map(int,line[1:6]);key=(s,ty,rev,h)
    if t=='D':
        if k!=8 or line[7]=='U':continue
        A,B,a,b,first=states[key];aa,bb=map(int,line[12:14])
        da=aa.bit_count()-a.bit_count();db=bb.bit_count()-b.bit_count()
        obs.append([*key,line[7],int(aa!=a),int(da<0),int(db>0),int(db<0),int(aa==a and db>0),int(not first and aa==a and db>0),da,db,(da+db)*12.5,int(line[14]),int(line[15])])
    elif t=='S' and k==8: states[key]=list(map(int,line[7:12]))
    elif t=='E': last[key]=int(line[6])
    elif t=='F':
        A,B,a,b,first,repeat,net,live,wa=map(int,line[6:])
        if A.bit_count()>=3:
            rs.append([*key,k,last.get(key,0),a,b,first,not first,not first and b.bit_count()>B.bit_count() and live>0,b.bit_count()==4])
x=pd.DataFrame(obs,columns='seed type rev h mode changed loss gain worse joint originalJoint dA dB dJ cells out'.split())
base=['seed','type','rev']
cols=list(x.columns[5:])
n=x.groupby(base).size()
x=x.join(n.rename('sizePair'),on=base)
x=x[x.sizePair==64].copy()
assert len(x)==250*64
x[['changed','loss','gain','worse','joint','originalJoint']]*=100
def save(z,f):
 z.to_csv(f+'.csv',mode='x');print(z.round(4).to_string())
y=x.groupby(['seed','mode'])[cols].mean()
save(y.groupby(level='mode').mean(),'postMoves')
print('P-C difference and exploratory +/- 2.8SE half width')
d=y.xs('P',level='mode')-y.xs('C',level='mode')
print(pd.DataFrame({'delta':d.mean(),'width':2.8*d.sem()}).round(4))
z=pd.DataFrame(rs,columns=base+['h','k','step','a','b','first','kept','strong','perfectB'])
other=z.pivot(index=base,columns='h',values='b')
z=z.join(((other[0]|other[1])==15).rename('noCommon'),on=base)
z['reason']=np.where(z.noCommon,'noCommon',np.where(z.step<=124,'noCandidate','unresolved'))
save(z.groupby(['reason','h']).agg(n=('k','size'),kept=('kept','sum'),strong=('strong','sum'),perfectB=('perfectB','sum')),'postStop')
z['band']=pd.cut(z.k,[-1,0,7,15,31,128])
save(z.groupby(['band','h'],observed=True).agg(n=('k','size'),kept=('kept','sum'),strong=('strong','sum')),'postDuration')
