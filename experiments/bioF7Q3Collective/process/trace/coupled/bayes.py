"""Independent increments only. No input from a circuit run, no device training."""
import csv
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parent / "out"
SEEDS = np.arange(89101, 89357)
N, T = len(SEEDS), 513
MODES = "grid iid shuffled skew burst mix clock singleton".split()
GROUPS = "direct1 direct2 direct3plus misaligned indirect shortempty longempty".split()
# Coordinates of a parity state are pair signs for 01,12,02 in this order.
PAIRS = np.array([[0, 1], [1, 2], [0, 2]])
Z = np.array([[a,b,a*b] for a in (1,-1) for b in (1,-1)])
INCIDENT = (np.arange(3)[:,None,None] == PAIRS).any(-1)
K = (1 + np.einsum("mi,ji,ki->mjk", INCIDENT, Z, Z)/2)/4


def masks(m):
    # Fair fluctuations of the shared sign, with one candidate center m.
    mask = np.array([0, 0, 1, 3, 4, 6, 7, 7])
    bits = (mask[:,None] >> np.arange(3)) & 1
    bits[:,[m,1]] = bits[:,[1,m]]
    return bits


def sample(seed):
    rng = np.random.default_rng(seed)
    m = rng.integers(3)
    bits = masks(m)[rng.integers(8,size=T-1)]
    hist = np.vstack((np.zeros(3,int),np.bitwise_xor.accumulate(bits,axis=0)))
    grid = rng.permuted(np.tile(np.arange(3),(T,1)),axis=1).ravel()
    shuffled = rng.permutation(grid)
    u = rng.random(3*T)
    iid = (3*u).astype(int)
    skew = rng.permutation(3)[np.searchsorted([0.1,0.4],u)]
    # Resample unless the previous branch persists. Visit zero is always fresh.
    pos = np.maximum.accumulate(np.where(rng.random(3*T)<0.85,0,np.arange(3*T)))
    jitter = np.arange(T)
    jitter[1::2] += 2*rng.integers(2,size=T//2)-1
    singleton = np.repeat(iid[::3],3)
    return m,hist,jitter,np.stack((grid,iid,shuffled,skew,iid[pos],skew[pos],grid,singleton))


def infer(obs):
    """Input restricted to visible bits, -1 otherwise, after same-time coalescing."""
    n,steps,_ = obs.shape
    known = (obs[:,:,PAIRS] >= 0).all(-1)
    pair = 1 - 2*(obs[:,:,PAIRS[:,0]] ^ obs[:,:,PAIRS[:,1]])
    ok = ((Z != pair[:,:,None,:]) & known[:,:,None,:]).sum(-1)==0
    alpha = np.zeros((n,3,4))
    alpha[:,:,0] = 1/3
    for t in range(steps):
        if t:
            alpha = np.einsum("nmj,mjk->nmk",alpha,K)
        alpha *= ok[:,t,None,:]
        den = alpha.sum((1,2),keepdims=True)
        assert (den>0).all()
        alpha /= den
    return alpha.sum(2)


def check():
    """Verify against direct 8-state Bayesian filtering, without parity compression."""
    assert (K>=0).all() and np.allclose(K.sum(2),1)
    states = (np.arange(8)[:,None] >> np.arange(3)) & 1
    prob = np.stack([np.bincount(masks(m) @ [1,2,4],minlength=8)/8 for m in range(3)])
    trans = prob[:,np.arange(8)[:,None]^np.arange(8)]
    # All visible subsets at t=1 and t=2, including skipped frames.
    a = np.vstack([np.where(visible,s,-1) for visible in states for s in states])
    a = np.unique(a,axis=0)
    obs = np.zeros((len(a)**2,3,3),int)
    obs[:,1] = np.repeat(a,len(a),axis=0)
    obs[:,2] = np.tile(a,(len(a),1))
    full = np.zeros((len(obs),3,8))
    full[:,:,0] = 1/3
    for t in (1,2):
        full = np.einsum("nmj,mjk->nmk",full,trans)
        visible = obs[:,t,None,:]
        full *= ((visible<0)|(visible==states)).all(-1)[:,None,:]
    post = full.sum(-1)
    feasible = post.sum(1)>0
    post = post[feasible]
    err = abs(infer(obs[feasible])-post/post.sum(1,keepdims=True)).max()
    assert err<1e-12
    return feasible.sum(),err


def value(lp,lq,e,f):
    both = (lp>=3)&(lq>=3)
    s,l = np.where(lp<3,e,f),np.where(lp<3,f,e)
    raw = np.where(both,4*e*f-e-f,2*s*(2*l-1))
    return raw,raw-np.where(both,e+f,2*s)/16


def prediction(lp,lq,u,x,v,y,direct):
    both = (lp>=3)&(lq>=3)
    ep,eq = np.int64(u==x),np.int64(v==y)
    es,el = np.where(lp<3,ep,eq),np.where(lp<3,eq,ep)
    corr = np.where(ep*eq,1,np.where((u==v)&(x==y)&direct,2.0**(u-x),0))
    expect = corr-np.where(both,(ep+eq)/2,el)
    return expect,expect-np.where(both,1-(ep+eq)/2,1-es)/16


def check_local():
    # Enumerate the joint change-bit distribution by exact finite convolution.
    # Shift the earliest start to zero. All eligible true spans fit in four steps.
    mask = masks(1)
    states = np.arange(4)
    count,worst = 0,0.
    spans = [(a,b) for a in range(5) for b in range(a,5)]
    for u,x in spans:
        for v,y in spans:
            if min(u,v):
                continue
            for j in (1,2):  # Physical pair (0,1) direct, (0,2) indirect.
                prob = np.array([1.,0.,0.,0.])
                for t in range(1,max(x,y)+1):
                    flip = mask[:,0]*(u<t<=x)+2*mask[:,j]*(v<t<=y)
                    prob = prob[states[:,None]^flip].mean(1)
                for lp,lq in ((3,3),(2,3),(3,2)):
                    exact = np.array(value(lp,lq,states&1,states>>1))@prob
                    theory = prediction(lp,lq,u,x,v,y,j==1)
                    worst = max(worst,abs(exact-theory).max())
                    count += 1
    assert worst==0
    return count,worst


def scores(path,bit,time,m):
    # Reconstruct recent endpoints using only branch and visit position.
    # True times and center are used only below for stratifying and predicting.
    col = np.arange(path.shape[1])
    last = np.where(path[:,:,None]==np.arange(3),col[None,:,None],-1)
    last = np.maximum.accumulate(last,axis=1)
    row = np.arange(N)[:,None]
    prev = last[row,col-1,path]
    prev[:,0] = -1
    total = np.zeros((N,len(GROUPS),5))
    for age in (1,2):
        now = col[age:]
        L = now-prev[:,age:]
        M = now-age-prev[:,:-age]
        ok = (prev[:,age:]>=0)&(prev[:,:-age]>=0)&(L<=6)&(M<=6)
        ok &= (path[:,age:]!=path[:,:-age])&(abs(L-age-M)<=2)&((L>=3)|(M>=3))
        if age==2:
            ok &= path[:,:-2]!=path[:,1:-1]
        i,t = np.nonzero(ok)
        p,q = t+age,t
        a,b = prev[i,p],prev[i,q]
        lp,lq = p-a,q-b
        e,f = bit[i,p]^bit[i,a],bit[i,q]^bit[i,b]
        raw,penalized = value(lp,lq,e,f)

        # Evaluation only. Empty actual intervals have sign +1.
        direct = (path[i,p]==m[i])|(path[i,q]==m[i])
        u,v = time[i,a],time[i,b]
        x,y = time[i,p],time[i,q]
        same = (u==v)&(x==y)
        ep,eq = (u==x).astype(int),(v==y).astype(int)
        expect,expect16 = prediction(lp,lq,u,x,v,y,direct)
        bad = ((lp>=3)&(ep==1))|((lq>=3)&(eq==1))
        group = np.select([bad,ep+eq>0,~direct,~same,x-u==1,x-u==2],
                          [6,5,4,3,0,1],default=2)
        for k,z in enumerate((np.ones_like(e),raw,expect,penalized,expect16)):
            np.add.at(total[:,:,k],(i,group),z)
    return total


def write(name,rows):
    with (OUT/name).open("w",newline="") as f:
        w = csv.writer(f,lineterminator="\n")
        for row in rows:
            w.writerow([f"{v:.12g}" if isinstance(v,(float,np.floating)) else v for v in row])


def main():
    OUT.mkdir(exist_ok=True)
    nobs,err = check()
    cases,worst = check_local()
    center,hist,jitter,paths = map(np.stack,zip(*(sample(seed) for seed in SEEDS)))
    gen = np.random.default_rng(20270202)
    draws = gen.integers(N,size=(10000,N))
    boot = np.zeros_like(draws,dtype=float)
    np.add.at(boot,(np.arange(len(draws))[:,None],draws),1)
    assert (boot.sum(1)==N).all()
    summary = [["mode","seeds","pair_frames","triple_frames","bayes","lo","hi","map_credit"]]
    local = [["mode","group","seeds","n","mean0","pred0","diff0_lo","diff0_hi",
              "mean16","pred16","diff16_lo","diff16_hi"]]
    byseed = [["mode","seed","center","pair_frames","triple_frames","p0","p1","p2","credit"]]
    for name,path in zip(MODES,paths.transpose(1,0,2)):
        tm = jitter if name=="clock" else np.broadcast_to(np.arange(T),(N,T))
        time = np.repeat(tm,3,axis=1)
        row = np.arange(N)[:,None]
        bit = hist[row,time,path]
        obs = np.full_like(hist,-1)
        obs[row,time,path] = bit
        k = (obs>=0).sum(2)
        pair,triple = (k>=2).sum(1),(k==3).sum(1)
        post = infer(obs)
        best = post.max(1)
        assert np.allclose(post.sum(1),1)
        if name=="singleton":
            assert np.allclose(best,1/3)
        tied = (best[:,None]-post)<1e-13
        credit = tied[np.arange(N),center]/tied.sum(1)
        ci = np.quantile(boot@best/N,[.025,.975])
        summary.append([name,N,pair.mean(),triple.mean(),best.mean(),*ci,credit.mean()])
        byseed.extend([name,s,m,x,y,*p,c] for s,m,x,y,p,c in zip(SEEDS,center,pair,triple,post,credit))
        stats = scores(path,bit,time,center)
        if name!="clock":
            assert not stats[:,-1,0].any()
        for label,z in zip(GROUPS,stats.transpose(1,0,2)):
            nt = z[:,0].sum()
            if not nt:
                continue
            item = [name,label,np.count_nonzero(z[:,0]),int(nt)]
            resampled = boot@z
            resampled = resampled[resampled[:,0]>0]
            for j in (1,3):
                diff = (resampled[:,j]-resampled[:,j+1])/resampled[:,0]
                ci = np.quantile(diff,[.025,.975]) if item[2]>1 else ["",""]
                item.extend([z[:,j].sum()/nt,z[:,j+1].sum()/nt,*ci])
            local.append(item)
    write("bayes.csv",summary)
    write("bayes-score.csv",local)
    write("bayes-seed1.csv",byseed[:1025])
    write("bayes-seed2.csv",byseed[:1]+byseed[1025:])
    print(f"Independent 8-state oracle vs 4-state filter: {nobs} patterns, max error {err:.3g}")
    print(f"Independent mask convolution vs local prediction: {cases} cases, max error {worst:.3g}")
    print((OUT/"bayes.csv").read_text(),end="")


if __name__=="__main__":
    main()
