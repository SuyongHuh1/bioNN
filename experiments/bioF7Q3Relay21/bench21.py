from phase import *
import csv,statistics as st
from concurrent.futures import ProcessPoolExecutor

def measure(seed,gap,label,rows,starts,mask,jobs,shift,lost,truth):
    target=Counter(map(repr,tagged(rows,starts)))
    correct=sum((target & Counter(map(repr,jobs))).values())
    m,c=train(jobs,seed+100000,1)
    ok=check(m,rows)
    return [seed,gap,label,sum(ok[:64]),sum(ok[64:]),sum(ok),
            sum(x==truth for x in mask),correct,len(jobs)-correct,128-correct,shift,lost]

def run(seed):
    rows=task(seed,'random')
    out=[]
    truth=(7,21)
    short=calibrate(128,seed+10000)
    full=calibrate(1024,seed+10000)
    for gap in [10,14,'jitter']:
        starts=timing(128,seed+123,gap)
        s=signals(rows,starts)
        for name,mask,ref,mode in [
            ('all',[DELAYS]*16,False,'none'),('given',[truth]*16,False,'none'),
            ('small',short,False,'none'),('fit',full,False,'none'),
            ('ref',full,True,'none'),('phase',full,False,'match'),
            ('both',full,True,'match'),('shuffle',full,False,'shuffle')]:
            jobs,shift,lost=bind(s,mask,seed+5000,ref,mode)
            if name in ('given','all'):assert jobs==list(requests(s,mask[0]))
            out.append(measure(seed,gap,name,rows,starts,mask,jobs,shift,lost,truth))
    return out

def report(out,name):
    with open(name+'.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('seed gap arm old new total lag_pairs exact extra missed shifted suppressed'.split())
        for rows in out:w.writerows(rows)
    print('gap arm old new total lag_pairs exact extra missed shifted suppressed')
    for col in zip(*out):
        print(*col[0][1:3],*[round(st.mean(x)/s,3) for x,s in zip(list(zip(*col))[3:],[.64,.64,1.28,1,1,1,1,1,1])])
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:report(list(pool.map(run,range(503000,503032))),'raw')
