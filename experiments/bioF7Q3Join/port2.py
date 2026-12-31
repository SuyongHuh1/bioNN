import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
from join import *
S={'formula':{},'circuit':CIRC}; D3=DEV[1:]; R=pool(life2,[(w,1500000+i,D3,S) for w in WORLD for i in range(12)]+[(k,9800+i,D3,S) for k in ('same','traits','face') for i in range(12)]); M=show2(R,D3,S,'formula')
fl=lambda x: float(x) if x not in('','nan') else np.nan; X={}
for r in csv.DictReader(open(B_+'bioF7Q3Vec/8_circuit.csv')): X.setdefault((r['device'],r['method']),{}).setdefault(r['world'],[]).append([fl(r[k]) for k in('lived','unlived','exception','news heard','news unheard')])
for d in D3:
    for n in S:
        a=small(M,d+'|'+n)[:,:,:5]; b=np.array([X[d,n][w] for w in WORLD]); print(d,n,'port minus csv, eight:',' '.join(ci(np.nanmean(a[:,:,i]-b[:,:,i],0)) for i in range(5)),'| made unlived:',' '.join(ci(np.array(M[d+'|'+n][k])[:,1]-np.array(X[d,n][k])[:,1]) for k in ('same','traits','face')),flush=True)
