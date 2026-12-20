"""Independent null models. No H-B code, fitting, or subject data.
Requires numpy, scipy. Execute python bio_followup.py in a writable folder.
"""
import csv
import numpy as np
from scipy.stats import binom,betabinom
from math import ceil
def save(name,head,rows):
    with open(name+'.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
N=[20,40,80]
Q=[70,75,80,85,90]
rows=[]
for n in N:
    for q in Q:
        t=(q*n+99)//100
        for d in (.1,.2):
            for rho in (0,.05,.15):
                c=1/max(rho,1e-10)-1
                p=binom.sf(n-t,n,d) if rho==0 else betabinom.sf(n-t,n,d*c,(1-d)*c)
                for k in (1,3,4,5,6,10):
                    rows.append([n,q,t,d,rho,k,p,-np.expm1(k*np.log1p(-p))])
save('loss','N threshold_pct min_hits dropout intra_step_corr gates single_miss sequence_miss',rows)
# Shared active columns. One of 8 cells per column per candidate. Each trial
# contains a true code and m coactive additional candidate codes. Test a stored
# branch NOT among the cued candidates, with an independent code in the same
# columns. Sampling is per column and without conditioning on trial failure.
# Equivalent exact probabilities, with direct hits assigned to the true code first.
rows=[]
for n in N:
 for q in Q:
    for m in (1,2,3,4,8,10,12,16,20):
        for c in (8,16):
            for d in (0,.1,.2):
                t=ceil(q*n/100)
                p=(1-d)*(1-(1-1/c)**(m+1))
                rows.append([n,q,m,c,d,p,binom.sf(t-1,n,p)])
save('union','N threshold_pct extra_contexts cells_per_column dropout expected_false_coverage false_gate',rows)
# Bio-2B: candidate paths after ambiguous prefix. Later cue turns on true
# candidate, plus random fractions of other paths. Each distractor is gated
# independently by column. Branches matching 16/20 (etc.) then race.
# Unique correct, multiple, false-only, no output. Tie score assumes uniform.
# The winning true label is used only for scoring and cue generation.
def synthetic(seed,n,c,k,overlap,drop,trials=4000):
    rng=np.random.default_rng(seed)
    codes=rng.integers(c,size=(trials,k,n),dtype=np.int16)
    target=rng.integers(k,size=trials); b=np.arange(trials)
    on=rng.random(codes.shape)<overlap
    on[b,target]=True
    active=np.zeros((trials,n,c),dtype=bool)
    i,j,h=np.where(on)
    active[i,h,codes[i,j,h]]=True
    active &= rng.random(active.shape)>=drop
    hits=active[b[:,None,None],np.arange(n)[None,None,:],codes].sum(2)
    for q in [70,80]:
        t=ceil(q*n/100)
        ok=hits>=t
        count=ok.sum(1)
        good=ok[b,target]
        # one randomly precommitted path, no reassignment after cue
        single=hits[b,0]>=t
        best=hits.max(1)
        # Diagnostic only: retain the actual input count above threshold.
        support_success=((best>=t)&(hits[b,target]==best))/(hits==best[:,None]).sum(1)
        rival=hits.copy();rival[b,target]=-1
        margin=hits[b,target]-rival.max(1)
        # Number of false branches above threshold with no single surviving
        # source supplying threshold evidence on its own (on + intact cells).
        eligible=ok.copy();eligible[b,target]=False
        i,j=np.where(eligible)
        maxone=np.zeros(len(i),int)
        for pos in range(k):
            maxone=np.maximum(maxone,((codes[i,j]==codes[i,pos]) & on[i,pos] & active[i[:,None],np.arange(n),codes[i,j]]).sum(1))
        yield [seed,n,c,k,overlap,drop,q,trials,good.mean(),(good&(count==1)).mean(),
          (count>1).mean(),((~good)&(count>0)).mean(),(count==0).mean(),
          (good/np.maximum(count,1)).mean(),(single&(target==0)).mean(),
          (eligible.any(1)).mean(),len(i),int((maxone<t).sum()),support_success.mean(),(margin>0).mean(),(margin==0).mean(),(margin<0).mean()]
rows=[]
for n in N:
 for c in [8,16]:
  for k in [2,4,8,16]:
   for ov in [.2,.6]:
    for d in [0,.2]:
        seed=43000+n*100+c*10+k+int(ov*10000)+int(d*100000)
        rows.extend(synthetic(seed,n,c,k,ov,d))
save('ambiguous','seed N cells_per_column candidates later_overlap dropout threshold_pct trials true_on unique_true multiple wrong_only silent uniform_tie_success early_fixed_success any_false false_branches no_single_source support_success positive_margin zero_margin negative_margin',rows)
for r in rows:
    if r[2]==8 and r[3] in [2,8,16] and r[4]==.6 and r[1]!=40 and (r[5]==0 and r[6]==80 or r[5]==.2 and r[6]==70):
        print(r[1:7],np.round(r[8:16],4),r[16:])
