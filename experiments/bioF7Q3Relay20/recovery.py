from run20 import *
def run_extra(seed):
    rows=task(seed,'random')
    out=[]
    for gap in (10,14,'jitter'):
        starts=[0]
        rng=random.Random(seed+123)
        for i in range(127):starts.append(starts[-1]+(rng.randint(4,19) if gap=='jitter' else gap))
        raw=signals(rows,starts)
        for mode,left in [('all',1),('mask',0),('mask',1),('mask',2),('tag',1)]:
            jobs=tagged(rows,starts) if mode=='tag' else requests(raw,range(1,27) if mode=='all' else (7,21))
            m,c=train(jobs,seed+100000,left)
            ok=check(m,rows)
            out.append([seed,gap,mode,left,sum(ok[:64]),sum(ok[64:]),sum(ok),c['retry'],c['cancel']])
    return out

def ambiguity():
    x=[('a','0',[(21,'0'),(30,'0')]),('c','1',[(7,'8'),(16,'1')])]
    y=[('a','0',[(21,'0'),(30,'1')]),('c','1',[(7,'8'),(16,'0')])]
    assert signals(x,[0,14])==signals(y,[0,14])
    assert tagged(x,[0,14])!=tagged(y,[0,14])
    assert list(requests(signals(x,[0,14]),(7,21)))==list(requests(signals(y,[0,14]),(7,21)))
    print('same observable stream, distinct Y assignments: verified')

if __name__=='__main__':
    ambiguity()
    with ProcessPoolExecutor(4) as pool:
        out=list(pool.map(run_extra,range(501000,501064)))
    with open('recovery.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('seed gap mode retries old new total extra cancelled'.split())
        for rows in out:w.writerows(rows)
    print('gap mode retries old new total extra cancelled')
    for col in zip(*out):
        print(*col[0][1:4],*[round(st.mean(xs)/scale,3) for xs,scale in zip(list(zip(*col))[4:],[.64,.64,1.28,1,1])])
