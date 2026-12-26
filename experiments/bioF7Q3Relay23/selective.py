"""Post hoc mixed-task confirmation. Gating acts before consolidation."""
from trial import *
from itertools import groupby

def choose(jobs,s,policy):
    # Short A arrival has been heard at a B if s+7 has a B spike.
    # Construct candidate arrival times from the learned pair, not labels.
    for t,group in groupby(jobs,key=lambda x:x[0]):
        candidates=list(group)
        delays={row[2][0][0] for _,row in candidates}
        if len(delays)>1 and len(s[t-9][2])==1 and len(s[t][3])==1:
            fast,slow=min(delays),max(delays)
            prior=t-9-slow+fast
            was_active=prior in s and bool(s[prior][2])
            if policy=='fresh' or (policy=='used' and was_active):
                candidates=[x for x in candidates if x[1][2][0][0]==fast]
            if policy=='old' or (policy=='used' and not was_active):
                candidates=[x for x in candidates if x[1][2][0][0]==slow]
        yield from candidates

def mixed(seed):
    rng=random.Random(seed)
    rows=[]
    ticks=[]
    targets=defaultdict(list)
    flags={}
    for i,t in enumerate(timing(84,seed+123)):
        a=str(i)
        g=str(rng.randrange(2))
        b,c=rng.sample(range(16),2)
        y,z=rng.sample(range(16),2)
        kind=rng.choice(['single','single','diff','same'])
        flags[a,g]=kind
        both=[(7,b,y),(21,b if kind=='same' else c,z)]
        for d,p,q in ([rng.choice(both)] if kind=='single' else both):
            rows.append((a,g,[(d,str(p)),(d+9,str(q))]))
            ticks.append(t)
            targets[a,g].extend([(d,1,str(p)),(d+9,2,str(q))])
    return signals(rows,ticks),targets,flags

def test(seed):
    mask=calibrate(1024,seed+10000)
    out=[]
    for kind in ('single','diff','same','mixed'):
        if kind=='mixed':s,expected,flags=mixed(seed)
        else:s,expected=inputs(seed,kind,'jitter')
        jobs=downstream(s,mask,seed,'random')
        for policy in ('base','old','fresh','used'):
            filtered=list(choose(jobs,s,policy))
            m,c=base_train(filtered,seed+100000,1)
            out.append([seed,kind,policy,score(m,expected)[0],len(jobs)-len(filtered)])
            if kind=='mixed':
                for name in ['single','diff','same']:
                    subset={k:v for k,v in expected.items() if flags[k]==name}
                    out.append([seed,'mixed-'+name,policy,score(m,subset)[0],0])
    return out
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        out=list(pool.map(test,range(510000,510128)))
    with open('selective.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('seed task policy accuracy removed'.split())
        for rows in out:w.writerows(rows)
    for kind in ('single','diff','same','mixed','mixed-single','mixed-diff','mixed-same'):
        cols=[[x[3] for rows in out for x in rows if x[1:3]==[kind,p]] for p in ('base','old','fresh','used')]
        dif=[b-a for a,b in zip(cols[0],cols[-1])]
        print(kind,*[round(st.mean(xs),4) for xs in cols],round(st.mean(dif),4),round(st.stdev(dif)/len(dif)**.5,4))
