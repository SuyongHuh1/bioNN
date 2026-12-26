from stream import *
import csv,statistics as st,random
from concurrent.futures import ProcessPoolExecutor

def score(rows,starts,seed,mode):
    if mode=='tag':jobs=tagged(rows,starts)
    else:jobs=requests(signals(rows,starts),range(1,27) if mode=='all' else (7,21))
    m,c=train(jobs,seed)
    ok=check(m,rows)
    if starts[1]==64:
        ref=Race(seed=seed)
        ref.slots,ref.retries=16,2
        for row in rows:ref.learn(*row)
        assert m.edges==ref.edges and m.port==ref.port
    h=len(rows)//2
    return [sum(ok[:h]),sum(ok[h:]),sum(ok),*[c[k] for k in ('requests','overlap','peak','cancel','empty')]]

def run(seed):
    rows=task(seed,'random')
    out=[]
    for delta in (64,19,14,10,7,4,'jitter'):
        starts=[0]
        rng=random.Random(seed+123)
        for i in range(127):starts.append(starts[-1]+(rng.randint(4,19) if delta=='jitter' else delta))
        for mode in ('all','mask','tag'):
            out.append([seed,delta,mode,*score(rows,starts,seed+100000,mode)])
    return out

def pair(seed):
    out=[]
    for gap,d in [(2,7),(14,21)]:
        for dist in [0,1,8]:
            rows=[('a','0',[(d,'0'),(d+9,'0')]),('c','1',[(7,str(dist)),(16,'1')])]
            for mode in ('all','mask','tag'):
                out.append([seed,str(gap)+'/'+str(dist),mode,*score(rows,[0,gap],seed,mode)])
    return out

def report(out,n,path):
    with open(path,'w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('seed gap mode old new total requests overlap peak cancel empty'.split())
        for rows in out:w.writerows(rows)
    print('gap mode old new total requests overlap peak cancel empty')
    for col in zip(*out):
        print(*col[0][1:3],*[round(st.mean(xs)/scale,3) for xs,scale in zip(list(zip(*col))[3:],[n/200,n/200,n/100,1,1,1,1,1])])
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        report(list(pool.map(run,range(499000,499032))),128,'raw.csv')
        pairs=list(pool.map(pair,range(500000,500256)))
        for gap in ['2','14']:
            report([[x for x in rows if x[1].startswith(gap+'/')] for rows in pairs],2,'pairs'+gap+'.csv')
