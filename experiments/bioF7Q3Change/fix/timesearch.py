"""The rival Q3-Vec's README says it was not compared with: a plain search that knows when. The same eight worlds and seeds as 7 (1490000-15). Nothing tuned here: the similarity is the folder's own search_ (power 4), the fading is the model's own (.1 a night).
time: neighbours' latest words, fading; my own word first.   time + 1 bit: my own word steps back if the neighbours agreed with it when I lived it."""
import sys,os,csv; from pathlib import Path; V_=os.environ.setdefault('BIONN',str(Path(__file__).resolve().parents[3]))+'/experiments/bioF7Q3Vec'; sys.path.insert(0,V_)
import devcheck as dc, lifemix as lm, numpy as np; from concurrent.futures import ProcessPoolExecutor
from speak import WORLD
V=4; KIND=dc.KIND
def stamped(W):
    n1,n2=len(W['e1']),len(W['e2']); return [(a,g,y,i*8//n1) for i,(a,g,y) in enumerate(W['e1'])]+[(a,g,y,28+i*2//max(1,n2)) for i,(a,g,y) in enumerate(W['e2'])]
def search(W,bit):
    A,G=W['A'],W['G']; T=np.full((A,G),-1); at=np.zeros((A,G)); n=np.zeros((A,G,V))
    for a,g,y,t in stamped(W): n[a,g,y]+=.9**(34-t); T[a,g]=y; at[a,g]=t
    P=np.where(n.sum(2)>0,(n+1e-3*np.eye(V)[T]).argmax(2),-1); X=np.eye(V)[P]*(P>=0)[...,None]; B=(P>=0)*1.; m=B@B.T; S=np.einsum('agv,bgv->ab',X,X)-m/V; np.fill_diagonal(S,0); w=np.maximum(S/np.maximum(m,1),0)**4
    now=np.einsum('ab,bgv->agv',w,X*(.9**(34-at))[...,None])
    if not bit: return np.where(P>=0,P,now.argmax(2))
    old=np.full((A,G),-1); early=np.zeros((A,G,V))       # what the others said by the time I last lived it: here, everything before the long rest
    for a,g,y,t in stamped(W):
        if t<28: early[a,g,y]+=1
    Pe=np.where(early.sum(2)>0,early.argmax(2),-1); Xe=np.eye(V)[Pe]*(Pe>=0)[...,None]; was=np.einsum('ab,bgv->agv',w,Xe); agreed=(was.max(2)>0)&(was.argmax(2)==P); mine=np.where((at<28)&agreed,now.argmax(2),P); return np.where(P>=0,mine,now.argmax(2))
def f(j):
    n,s=j; v=WORLD[n]; W=lm.qw.real(s,**v) if 'name' in v else lm.qw.world(s,**v); ag=np.array([(a,g) for a,g,_ in W['Q']]); sc=lambda P:[100*(P[ag[:,0],ag[:,1]]==W['y'])[W['c']==k].mean() if (W['c']==k).any() else np.nan for k in KIND]
    return n,s,dict(search=sc(lm.search_(W)),time=sc(search(W,0)),bit=sc(search(W,1)))
if __name__=='__main__':
    import warnings; warnings.filterwarnings('ignore')
    with ProcessPoolExecutor(os.cpu_count()) as ex: R=list(ex.map(f,[(w,1490000+i) for w in WORLD for i in range(16)]))
    fl=lambda x: float(x) if x not in('','nan') else np.nan; C={(r['world'],int(r['seed']),r['method']):[fl(r[k]) for k in('lived','unlived','exception','news heard','news unheard')] for r in csv.DictReader(open(V_+'/7_spill.csv')) if r['part']=='repo' and r['device']=='ideal'}
    M={}
    for n,s,o in R:
        o=dict(o,**{'Q3':C[n,s,'Q3'],'Q3-Vec':C[n,s,'new']})
        for k,x in o.items(): M.setdefault(k,{}).setdefault(n,[]).append(x)
    M={k:np.array([v[w] for w in WORLD]) for k,v in M.items()}
    for k,x in M.items(): print(f'{k:8s}',' '.join(f'{c} {v:.1f}' for c,v in zip(KIND,np.nanmean(np.nanmean(x,1),0))),'| all',round(float(np.nanmean(x,2).mean()),1))
    for k in ('time','bit','search'):
        z=M['Q3-Vec']-M[k]; a=np.nanmean(z,2).mean(0); print('Q3-Vec minus',k,'|',' '.join(f'{c} {np.nanmean(np.nanmean(z[:,:,i],0)):+.1f} ± {1.96*np.nanstd(np.nanmean(z[:,:,i],0),ddof=1)/4:.1f}' for i,c in enumerate(KIND)),f'| all {a.mean():+.1f} ± {1.96*a.std(ddof=1)/4:.1f}')
