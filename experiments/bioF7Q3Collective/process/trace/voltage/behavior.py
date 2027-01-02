"""Additional paired behavior summaries. Keep distinct from preregistered decisions."""
import pandas as pd
import numpy as np
import sys
from pathlib import Path
a=pd.read_csv(Path(sys.argv[1])/'test-g.csv')
assert len(a)==49152
ix=np.random.default_rng(1871200).integers(0,256,(20000,256))
for mode,x in a.groupby(a.kind.str.rstrip('01')):
    print(mode)
    p=x[x.cell=='P'].copy()
    print('P F joint correct, then G direction with forced outputs')
    for i,r in p.groupby('fOK'):
        print('fOK',i,len(r),r.correct.sum(),r.wrong.sum(),r.bRight.sum(),r.bWrong.sum())
    print('quartile of forced write difference, G changed, correct, wrong')
    for i,r in p.groupby(pd.qcut(p.write,4,labels=False)):
        print(i,len(r),r.forcedDiff.sum(),r.correct.sum(),r.wrong.sum())
    k=x[x.fixed==0].copy()
    k['pair']=k.nativeRight*k.fOK
    for field in ['pair','nativeRight']:
        y=k.groupby(['seed','cell'])[field].mean().unstack()
        d=(y.P-y['T']).to_numpy()
        print('unforced',field,'T P %, delta pp descriptive paired CI',
              *np.round(np.r_[y['T'].mean(),y.P.mean(),d.mean(),np.quantile(d[ix].mean(axis=1),[.025,.975])]*100,4))
    print('natural F both outputs correct, G both first choices correct in every pair (N not required)')
    print(k.groupby(['cell','seed']).pair.min().groupby(level=0).sum().to_dict())
