import numpy as np,os
L=[l.strip().split(',') for l in open(os.environ.get('RAW','raw')+'/out.csv') if l[0]=='Q'];print('회로',len({(l[1],l[2]) for l in L}))
for nm in ('A_ctx','A_cue','B_same','B_split'):
    x=[l for l in L if l[3]==nm and int(l[7])>=5];f=np.array([int(l[8])/max(1,int(l[8])+int(l[9])) for l in x]);s=np.array([l[1] for l in x]);k=np.array([f[s==u].mean() for u in sorted(set(s))]);print(nm,'함께 쓴 세포 %.0f 순서 뒤집힘 %.1f%% ± %.1f'%(np.mean([int(l[7]) for l in x]),100*k.mean(),350*k.std(ddof=1)/len(k)**.5))
