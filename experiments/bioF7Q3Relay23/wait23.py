"""Exploratory fixed-latency confirmation from three B arrival windows."""
from selective import *

def delayed(jobs,s):
    for t,items in groupby(jobs,key=lambda x:x[0]):
        candidates=list(items)
        delays={r[2][0][0] for _,r in candidates}
        if len(delays)>1 and len(s[t-9][2])==len(s[t][3])==1:
            short,long=min(delays),max(delays)
            prev=t-9-(long-short)
            later=t-9+(long-short)
            early=prev in s and bool(s[prev][2])
            late=later in s and bool(s[later][2])
            if early!=late:
                d=short if early else long
                candidates=[x for x in candidates if x[1][2][0][0]==d]
        for _,r in candidates:yield t+5,r

def evaluate(seed):
    mask=calibrate(1024,seed+10000)
    assert all(pair==(7,21) for pair in mask)
    s,expected,flags=mixed(seed)
    jobs=downstream(s,mask,seed,'random')
    out=[]
    for mode in ('base','used','wait'):
        req=list(delayed(jobs,s) if mode=='wait' else choose(jobs,s,mode))
        m,_=base_train(req,seed+100000,1)
        out.append([seed,mode,len(jobs)-len(req),score(m,expected)[0],
                *[score(m,{k:v for k,v in expected.items() if flags[k]==name})[0] for name in ('single','diff','same')]])
    return out

if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        out=list(pool.map(evaluate,range(511000,511128)))
    with open('wait.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('seed policy removed all single diff same'.split())
        for rows in out:w.writerows(rows)
    for col in zip(*out):
        print(col[0][1],*[round(st.mean(x),4) for x in list(zip(*col))[2:]])
    for k in range(3,7):
        delta=[rows[2][k]-rows[0][k] for rows in out]
        print('wait-base pp SE',round(st.mean(delta),4),round(st.stdev(delta)/len(delta)**.5,4))
