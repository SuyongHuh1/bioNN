"""Do unrelated cues stay unlinked when there are more than two answers, or when changes are rare? python3 kinds.py first n"""
import sys; from final import *; import coworld as wo
CASES=[(2,.5),(3,2/3),(4,.75),(4,.5),(4,.2),(2,.2),(2,.8)]; SETS={'first':FIRST,'final':FINAL}
def one(j):
    s,K,rho,law,G,fr=j; r,cue,st=wo.stream_general(s,G,fr,law,K,rho); ev=wo.interleave(r,st); A=24; iu=np.triu_indices(A,1); same=np.zeros((A,A),bool); o={}
    for c in cue: same[np.ix_(c,c)]=True
    want={'S':(1,0,1),'E':(1,1,0),'none':(0,0,0)}
    for n,k in SETS.items():
        m=Join(A,G,s+1,'FeFET (HZO)',**k).live(ev,4); b=ties(m)>.1; gr=[tuple(int(b[c[i],c[j_]]) for i,j_ in((0,1),(1,2),(0,2)))==want[q] for c,q in zip(cue,wo.KINDS)]; ends=ties(m); w=[ends[c[0],c[1]] for c,q in zip(cue,wo.KINDS) if q!='none']; o[n]=[np.mean(gr[:6]),np.mean(gr[6:]),(b&~same)[iu].sum()/(~same)[iu].sum(),np.mean(w),ends[iu][(~same)[iu]].mean()]
    return (K,rho,law),o
if __name__=='__main__':
    lo,n=int(sys.argv[1]),int(sys.argv[2]); R=pool(one,[(s,K,rho,law,16,513) for law in ('both','skew') for K,rho in CASES for s in range(lo,lo+n)]); print('answers, rate, visits | rule | related threes exact, unrelated threes closed, false links outside, mean contact of direct pairs, of strangers')
    for c in dict.fromkeys(x[0] for x in R):
        for n_ in SETS: print(c[0],'%.2f'%c[1],c[2],'|',n_,'|',' '.join('%.3f'%v for v in np.mean([o[n_] for k,o in R if k==c],0)),flush=True)
