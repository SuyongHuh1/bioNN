import numpy as np,os,glob
R=[l.strip().split(',') for f in sorted(glob.glob(os.environ.get('RAW','raw')+'/*.csv')) for l in open(f) if l[0]=='R'];pc=lambda x:bin(int(x)).count('1')*25
for a in ['I','E1','E4','E16','E64','C1','C4','K1','K4']:
    v=[r for r in R if r[4]==a and r[5]!='15'];print(a,len(v),'A %.1f B %.1f 양쪽만점 %d 쓰기 %.0f'%(np.mean([pc(r[6]) for r in v]),np.mean([pc(r[7]) for r in v]),sum(r[6]==r[7]=='15' for r in v),np.mean([int(r[13]) for r in v])))
