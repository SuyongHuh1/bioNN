"""Post hoc terminal-only pruning. Preserve the two rails at B."""
from test_ring import Ring,task,check,st,csv

class Terminal(Ring):
    def learn(self,a,g,events):
        ok=super().learn(a,g,events)
        if ok:
            # Both B cells are needed for Y0. Y1 drives no further event.
            for s in self.edges:
                if s[0]==1:
                    self.edges[s]={edge for edge in self.edges[s] if edge[1][2]==0}
        return ok

def run(seed,w,r):
    rows=task(seed,'random')
    net=Terminal(w,r,True,seed+100000)
    full=Ring(w,r,True,seed+100000)
    for i,row in enumerate(rows):
        if i==64:
            for m in [net,full]:m.rng.seed(seed+200000)
        a=net.learn(*row)
        b=full.learn(*row)
        assert a==b
    assert net.port==full.port
    assert all(full.recall(a,g)==net.recall(a,g) for a,g,_ in rows)
    ok=check(net,rows)
    return [seed,w,r,sum(ok[:64]),sum(ok[64:]),sum(ok),len(net.port),
            sum(map(len,full.edges.values())),sum(map(len,net.edges.values()))]

if __name__=='__main__':
    with open('compact.csv','w',newline='') as f:
        wr=csv.writer(f,lineterminator='\n')
        wr.writerow('seed width radius old new total used edges terminal'.split())
        for w,r in [(8,1),(7,1),(7,2)]:
            rows=[run(i,w,r) for i in range(496000,496128)]
            wr.writerows(rows)
            print(w,r,*[round(st.mean(c)/d,3) for c,d in zip(list(zip(*rows))[3:],(.64,.64,1.28,1,1,1))])
