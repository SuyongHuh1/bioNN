import numpy as np,os,glob
R=[l.strip().split(',') for f in sorted(glob.glob(os.environ.get('RAW','raw')+'/*.csv')) for l in open(f) if l[0]=='R'];pc=lambda x:bin(int(x)).count('1')*25
for a in ['I0','P0','I16','P16','I64','P64']:
    v=[r for r in R if r[4]==a and r[5]!='15'];print(a,len(v),'A %.1f B %.1f 양쪽만점 %d 그중 A를 잃은 적 없음 %d'%(np.mean([pc(r[6]) for r in v]),np.mean([pc(r[7]) for r in v]),sum(r[6]==r[7]=='15' for r in v),sum(r[6]==r[7]=='15' and r[8]=='0' for r in v)))
