from run import ROOT
import numpy as np,pandas as pd
for task,keys,size in [('grid','N columns cells encoding drop q',1800),('delay','N cells overlap kept drop q',1200),('stress','common bias control',360)]:
 f=pd.read_csv(ROOT/(task+'.csv'))
 assert len(f)==size and not f.isna().any().any()
 if task=='grid':
    assert np.allclose(f.margin_pos+f.margin_zero+f.margin_neg,1)
    assert np.allclose(f.miss-f.rescued,f.silent+f.wrong_only)
    assert np.allclose(f.false_gate,f.mixed+f.wrong_only)
    assert np.allclose(f['first'][f.false_gate==0],f.uniform[f.false_gate==0])
 if task=='delay':
    a=f.query('overlap==1 and drop==0 and kept==16')
    assert np.allclose(a.uniform,1/16) and np.allclose(a.strongest,1/16)
    assert abs(a['first'].mean()-1/16)<.02
 if task=='stress':
    assert f.groupby(['seed','common','bias']).active.nunique().max()==1
 f.groupby(keys.split()).mean().drop(columns=['seed']).to_csv(ROOT/(task+'_mean.csv'))
 print(task,len(f),'ok')
