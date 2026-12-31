import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
from join import *; import time
t=time.time(); S=range(1490000,1490016); R=pool(life,[(w,s,DEV,{'port':{}}) for w in WORLD for s in S]); print('seconds',time.time()-t); M=showlife(R,DEV,['port'])
fl=lambda x: float(x) if x not in('','nan') else np.nan; X={(r['world'],int(r['seed']),r['device']):[fl(r[k]) for k in('lived','unlived','exception','news heard','news unheard')] for r in csv.DictReader(open(B_+'bioF7Q3Vec/7_spill.csv')) if r['part']=='repo' and r['method']=='new'}
for d in DEV:
    a=np.array([[X[w,s,d] for s in S] for w in WORLD]); z=M[d+'|port'][:,:,:5]-a; print(d,'port minus csv',' '.join(f'{c} {np.nanmean(np.nanmean(z[:,:,i],1)):+.1f} ± {1.96*np.nanstd(np.nanmean(z[:,:,i],0),ddof=1)/4:.1f}' for i,c in enumerate(KIND)))
O=json.load(open(J_.parent/'bioF7Q3Change/fix/devices.json')); R=pool(exam,[(8500+i,DEV,{'port':{}},(0,.2)) for i in range(24)]); showexam(R,DEV,['port'],(0,.2)); print('seconds',time.time()-t)
