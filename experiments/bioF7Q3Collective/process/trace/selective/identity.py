from pathlib import Path
import pandas as pd
import sys
from stats import digest,csv
out=Path(sys.argv[1])
d=pd.read_csv(out/'identity.csv')
assert len(d)==256*2*3*2 and not d.duplicated(['seed','d','mode','side']).any()
d['transfer']=d.transferMargin>0
d['flip1']=d.m1>0
d['flip6']=d.m6>0
rows=[]
for (lag,k),s in d.groupby(['d','mode']):
    t=s[s.transfer]
    rows.append([lag,k,len(t),int(t.certified.sum()),int(t.flip1.sum()),int(t.flip6.sum()),
                 s.errFirst.max(),s.errSix.max(),t['bound'].max()])
csv(pd.DataFrame(rows,columns='d mode transfer certified flip1 flip6 maxFirstError maxSixError maxBound'.split()),
    out/'identity-summary.csv')
digest(out,['identity.csv','identity-summary.csv'])
