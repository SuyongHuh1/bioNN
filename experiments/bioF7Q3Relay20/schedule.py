"""Source-side experiment only. Moves an entire episode before it is emitted."""
from run20 import *
def schedule(times):
    used=set()
    out=[]
    for t in times:
        t=max(t,out[-1]+1) if out else t
        while t-14 in used:t+=1
        used.add(t)
        out.append(t)
    assert all(t-14 not in used for t in out)
    return out

def study(seed):
    data=task(seed,'random')
    rng=random.Random(seed+123)
    out=[]
    for gap in (14,7,'jitter'):
        starts=[0]
        for _ in range(127):
            starts.append(starts[-1]+(rng.randint(4,19) if gap=='jitter' else gap))
        fixed=schedule(starts)
        delta=[a-b for a,b in zip(fixed,starts)]
        shuffled=delta.copy()
        random.Random(seed+234).shuffle(shuffled)
        random_shift=[t+d for t,d in zip(starts,shuffled)]
        for name,times in [('raw',starts),('shuffle',random_shift),('avoid',fixed)]:
            assert all(b>a for a,b in zip(times,times[1:]))
            jobs=list(requests(signals(data,times),(7,21)))
            if name=='avoid':assert sorted(jobs)==tagged(data,times)
            m,c=train(jobs,seed+100000,1)
            ok=check(m,data)
            out.append([seed,gap,name,sum(ok[:64]),sum(ok[64:]),sum(ok),len(jobs),
                        sum(a-b for a,b in zip(times,starts))/128,max(a-b for a,b in zip(times,starts))])
    return out
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        d=list(pool.map(study,range(502000,502064)))
    print('gap arm old new total jobs mean_wait mean_peak_wait')
    with open('schedule.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('seed gap arm old new total jobs wait peak'.split())
        for rows in d:w.writerows(rows)
    for col in zip(*d):
        print(*col[0][1:3],*[round(st.mean(x)/s,4) for x,s in zip(list(zip(*col))[3:],[.64,.64,1.28,1,1,1])])
