from experiment import Race,Ring,task,report,check,ProcessPoolExecutor,Path,tempfile

def run_retry(seed):
    data=task(seed,'random')
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'model'
        for k,n in [(0,0),(64,0),(64,1),(8,2),(16,2),(512,0)]:
            cls=Race if k else Ring
            m=cls(seed=seed+100000)
            m.log=[]
            for i,row in enumerate(data):
                if i==64:
                    m.save(path)
                    z=cls.load(path,seed=seed+200000)
                    assert m.edges==z.edges and m.port==z.port
                    z.log=m.log
                    m=z
                m.slots,m.retries=k,n
                ok=m.learn(*row)
                if not k:m.log.append((int(ok),0))
            acc=check(m,data)
            # Each rejected or multi-winner write must explain one error.
            assert acc==[count==1 for count,t in m.log]
            rows.append([seed,f'{k}x{n}',sum(acc[:64]),sum(acc[64:]),sum(acc),len(m.port),
                sum(i//8!=int(b) for i,b in m.port.items()),sum(map(len,m.edges.values())),
                sum(c>1 for c,t in m.log),sum(c==0 for c,t in m.log),sum(t for c,t in m.log)/128])
    return rows

if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:report(list(pool.map(run_retry,range(498000,498128))),'retry.csv')
