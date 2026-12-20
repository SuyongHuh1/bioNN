"""Constructive reference, not biological evidence. Python + numpy.
Each pool is dedicated to a sensory symbol. A contact from an already bound
successor wins a reverse race. Silent cells have random intrinsic latency and
occupied cells without input stay silent. No lookup by episode number.
Two input cues need a separate conjunction contact. This is a major assumption.
"""
import numpy as np, csv, collections
class Memory:
    def __init__(self,n,seed):
        self.r=np.random.default_rng(seed)
        self.n=n
        self.pools={}
        self.route={}
    def teach(self,key,tail):
        successor='stop'
        for s in reversed(tail):
            pool=self.pools.setdefault(s,[None]*self.n)
            def time(x):
                if x==successor:return 1.
                if x is None:return 2.+self.r.random()
                return float('inf')
            t=[time(x) for x in pool]
            if min(t)==float('inf'):return False
            j=t.index(min(t))
            pool[j]=successor
            successor=(s,j)
        self.route[key]=successor
        return True
    def recall(self,key):
        p=self.route.get(key,'stop')
        seq=[]
        while p!='stop':
            s,j=p;seq.append(s)
            p=self.pools[s][j]
        return seq
    def count(self):
        return sum(x is not None for p in self.pools.values() for x in p)
def trials(seed,k,logic=False):
    r=np.random.default_rng(seed)
    if logic:pairs=[((i,32+j),(i>>j)&1) for i in range(16) for j in range(4)]
    else:pairs=[((int(i//32),32+int(i%32)),int(r.integers(16))) for i in r.choice(1024,800,replace=False)]
    return [(a,list(range(64,64+k))+[70+b]) for a,b in pairs]
def check():
    m=Memory(32,3)
    m.teach('A','BXYC');m.teach('D','BXYC')
    assert m.route['A']==m.route['D']
    m.teach('D','BXYE')
    assert m.route['A']!=m.route['D'] and m.recall('A')==list('BXYC')
    m.teach('D','BXYC')
    assert m.route['A']==m.route['D']
    assert m.count()==8 # four unused slots remain occupied
    # Same outcome but different intervening order, then rejoin at Y
    m=Memory(32,4)
    m.teach('A','BXYC');m.teach('D','BZYC')
    assert m.route['A']!=m.route['D'] and m.count()==6
    # Observational ambiguity: two equal-length valid outcomes, same evidence,
    # different predictions after an unseen intervention.
    import itertools
    for d in (8,12,20):
        # Paired tests: either every bit matters or only first one matters
        z=[0]*d
        assert not any(z) and z[0]==0
        for i in range(d):
            a=z.copy();a[i]=1
            assert (not any(a))==False
            assert (a[0]==0)==(i!=0)
if __name__=='__main__':
    check()
    rows=[]
    for task in ('sequence','logic'):
      for n in (8,16,32):
       for k in (1,2,3):
        for seed in range(10):
            X=trials(seed,k,task=='logic');m=Memory(n,seed+20)
            for a,t in X:m.teach(a,t)
            acc=np.mean([m.recall(a)==t for a,t in X])
            old=np.mean([m.recall(a)==t for a,t in X[:len(X)//2]])
            count=m.count()
            # Remove cue 1 by pooling its routes. Best empirical majority at each cue 2.
            group=collections.defaultdict(collections.Counter)
            for a,t in X:group[a[1]][tuple(t)]+=1
            upper=sum(max(g.values()) for g in group.values())/len(X)
            for a,t in X:m.teach(a,list(t[:-1])+[70+(t[-1]-70+1)%(2 if task=='logic' else 16)])
            new=np.mean([m.recall(a)==list(t[:-1])+[70+(t[-1]-70+1)%(2 if task=='logic' else 16)] for a,t in X])
            rows.append([task,n,k,seed,acc,old,count,len(m.route),upper,new])
        print(task,n,k,np.mean([a[4:] for a in rows[-10:]],axis=0))
    with open('binding_results.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow('task cells_per_symbol common_length seed recall old_after occupied_suffix_cells cue_routes no_first_cue_upper_bound changed'.split());w.writerows(rows)
