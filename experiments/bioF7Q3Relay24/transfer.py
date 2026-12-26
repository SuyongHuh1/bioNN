"""Post hoc test of a different learned pair with the tick-driven trigger."""
from test24 import *
from trigger import Trigger

def transfer(seed):
    mask=calibrate(1024,seed+10000,(5,18))
    assert len(set(mask))==1
    d1,d2=mask[0]
    data=[(k,a,g,[(5 if d==7 else 18,b,y) for d,b,y in paths])
          for k,a,g,paths in task24(seed)]
    times=timing(84,seed+123)
    starts=set(times)
    out=[]
    for name,delta in [('direct',None),('old',14),('learned',d2-d1)]:
        if delta:
            unit=Trigger(delta)
            sent=[t for t in range(times[-1]+2) if unit.step(t in starts)]
        else:sent=times
        assert len(sent)==84
        p,ts,rows=emit(data,sent)
        jobs=downstream(p,mask,seed,'random')
        if name=='learned':assert sorted(jobs)==tagged(rows,ts)
        m,_=train(jobs,seed+100000,1)
        out.append([seed,name,*score(m,data),(sum(sent)-sum(times))/84])
    return out

if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        out=list(pool.map(transfer,range(513000,513064)))
    with open('transfer.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('seed arm total old new single diff same avg_wait'.split())
        for rows in out:w.writerows(rows)
    for group in zip(*out):
        print(group[0][1],*[round(st.mean(x),4) for x in list(zip(*group))[2:]])
