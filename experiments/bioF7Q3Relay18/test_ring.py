from ring import Ring,Path,sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bioF7Q3Relay17'))
from run import task,check
import csv,tempfile,statistics as st,itertools
from concurrent.futures import ProcessPoolExecutor

def trial(seed):
    rows=task(seed,'random')
    out=[]
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'m.json'
        for w,r,s in itertools.product((8,6,4),range(3),(1,0)):
            m=Ring(w,r,s,seed+100000)
            accepted=[m.learn(*row) for row in rows[:64]]
            before=check(m,rows[:64])
            m.save(p)
            z=Ring.load(p,w,r,s,seed+200000)
            assert m.port==z.port and m.edges==z.edges
            m=z
            accepted.extend(m.learn(*row) for row in rows[64:])
            after=check(m,rows)
            assert after==accepted and before==after[:64]
            assert not m.recall('0',None) and not m.recall(None,'1')
            assert not m.recall('0','0',blocked={1})
            borrowed=sum(i//w!=int(b) for i,b in m.port.items())
            out.append([seed,w,r,s,sum(before),sum(after[:64]),sum(after[64:]),sum(after),len(m.port),borrowed,sum(map(len,m.edges.values()))])
    return out

if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        results=list(pool.map(trial,range(496000,496128)))
    with open('raw.csv','w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('seed width radius reuse before old new total used borrowed edges'.split())
        for rows in results:writer.writerows(rows)
    print('w r reuse old new total used borrowed edges pass')
    for col in zip(*results):
        print(*col[0][1:4],*[round(st.mean(c)/d,3) for c,d in zip(list(zip(*col))[5:],(.64,.64,1.28,1,1,1))],
              sum(min(a[5:7])>=61 for a in col))
    for j,d in [(5,.64),(6,.64),(7,1.28),(10,1)]:
        diffs=[(a[2][j]-a[0][j])/d for a in results]
        print('delta',j,round(st.mean(diffs),4),'SE',round(st.stdev(diffs)/128**.5,4))
