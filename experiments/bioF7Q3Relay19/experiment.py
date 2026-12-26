from race import Race,Ring,decay,Path,sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bioF7Q3Relay17'))
from run import task,check
from concurrent.futures import ProcessPoolExecutor
import tempfile,random,copy,statistics as st,csv

def run(seed):
    data=task(seed,'random')
    rows=[]
    def record(label,m):
        ok=check(m,data)
        log=getattr(m,'log',[])
        rows.append([seed,label,sum(ok[:64]),sum(ok[64:]),sum(ok),len(m.port),
            sum(i//8!=int(b) for i,b in m.port.items()),sum(map(len,m.edges.values())),
            sum(n>1 for n,t in log),sum(n==0 for n,t in log),
            sum(t for n,t in log)/128])
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'net.json'
        for name,k,lag,r,fb in [('ref',0,0,1,True),('race',64,1,1,True),('fast',8,1,1,True),
             ('fine',512,1,1,True),('open',64,None,1,True),('home',64,1,0,True),
             ('noY',64,1,1,False),('late',64,4,1,True)]:
            cls=Race if k else Ring
            m=cls(8,r,True,seed+100000)
            for i,row in enumerate(data):
                if i==64:
                    m.save(path)
                    z=cls.load(path,8,r,True,seed+200000)
                    assert m.edges==z.edges and m.port==z.port
                    z.log=m.log
                    m=z
                m.slots,m.lag,m.feedback=k,lag,fb
                ok=m.learn(*row)
                if not k:
                    if not hasattr(m,"log"):m.log=[]
                    m.log.append((int(ok),0))
            assert not m.recall('0',None) and not m.recall(None,'0')
            assert not m.recall('0','0',blocked={1})
            record(name,m)
            if name=='race':
                for tag,probes in [('all',data),('recent',data[64:]),('mixed',random.Random(seed+300000).sample(data,64))]:
                    z=copy.deepcopy(m)
                    decay(z,probes)
                    record(tag,z)
    return rows

def report(results,path):
    with open(path,'w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('seed arm old new total used borrowed edges multi refused mean_time'.split())
        for rows in results:writer.writerows(rows)
    print('arm old new total used borrowed edges multi refused mean_time pass')
    for col in zip(*results):
        print(col[0][1],*[round(st.mean(c)/d,4) for c,d in zip(list(zip(*col))[2:],(.64,.64,1.28,1,1,1,1,1,1))],sum(min(a[2:4])>=61 for a in col))
    diff=[(x[1][4]-x[0][4])/1.28 for x in results]
    print('delta pp SE',st.mean(diff),st.stdev(diff)/len(diff)**.5)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:report(list(pool.map(run,range(497000,497064))),'raw.csv')
