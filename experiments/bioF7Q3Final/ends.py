"""From charges to answers: 48 leaking cells -> leaking range -> one of four cue lines -> Q3-Final. One three, sixteen situations of one history each, then a situation that never changed.
BUILD=dir python3 ends.py first n out.csv"""
import os,subprocess,sys,itertools; from final import *; import coworld as wo
B=os.environ.get('BUILD',''); CUT=HERE_.parent/'bioF7Q3Collective/process/trace/forget/cuts.txt'
def charges(s,mix,G,fr,ex):
    o=subprocess.run([B+'/q3front',*map(str,(s,mix,G,fr,ex))],stdin=open(CUT),capture_output=True,text=True,check=True).stdout.split('\n'); v=o[1].split()[1:]; return np.array(o[0].split()[1:],float),np.array(v[::2],int),np.array(v[1::2],float)
class Range:      # two leaking edges and two comparators; empty range first
    def __init__(s): s.lo=s.hi=None
    def see(s,x):
        if s.lo is None: s.lo=s.hi=x
        s.lo+=(x-s.lo)/2048; s.hi+=(x-s.hi)/2048; s.lo=min(s.lo,x); s.hi=max(s.hi,x)
    def read(s,x): d=2*x-s.lo-s.hi; return int(d>0)+2*int(5*abs(d)>4*(s.hi-s.lo))
def one(j):
    s,mix,dev=j; G,fr=16,513; w,x,J_=charges(s,mix,G,fr,400); R=Range(); [R.see(v) for v in w]; line=[]
    for v in J_: line.append(R.read(v)); R.see(v)
    line=np.array(line); seen=[set(line[x==i]) for i in range(3)]; sep=all(len(q)==1 for q in seen) and len(set.union(*seen))==3; n=G*3*fr; r=np.random.default_rng(s); rows=[]
    lab=r.permutation(np.repeat(np.arange(G),3*fr)); hist={}
    for k in ('S','E'):
        hist[k]=[np.concatenate([[0],np.bitwise_xor.accumulate(r.choice(wo.masks(k),fr-1))]) for g in range(G)]
    jump=[np.where(np.arange(fr)%2==1,np.minimum(np.arange(fr)-1+2*r.integers(0,2,fr),fr-1),np.arange(fr)) for g in range(G)]
    for perm in itertools.permutations(range(3)):      # which path plays S, E, P
        role=np.argsort(perm); ok={}; gr=True
        for k in ('S','E'):
            val=np.array([[r.permutation(4)[:2] for _ in range(G)] for _ in range(3)]); ct=[0]*G; ev=[]
            for i in range(n): g=lab[i]; h=hist[k][g][jump[g][ct[g]//3]]; ct[g]+=1; ro=role[x[i]]; ev.append((line[i],g,int(val[ro,g,(h>>ro)&1])))
            m=Join(4,G+1,s+1,dev,**FINAL); m.live(ev,32); q={i:[line[t] for t in range(n,n+400) if x[t]==i] for i in range(3)}; nx=lambda ro: q[perm[ro]].pop(0)
            new=int(r.integers(4)); old=[(new+1+int(j))%4 for j in r.permutation(3)]; m.live([(nx(ro),G,old[ro]) for _ in range(4) for ro in range(3)],4); m.live([],4)
            b=ties(m)>.1; L_=[line[x==perm[i]][-1] for i in range(3)]; e=(b[L_[0],L_[1]],b[L_[1],L_[2]],b[L_[0],L_[2]]); gr&=tuple(map(int,e))==((1,0,1) if k=='S' else (1,1,0)); P=m.out(); ok[k,'pre']=all(P[L_[i],G]==old[i] for i in range(3))
            for c in (1,0):
                z=m.copy(c+3); qq={i:list(v) for i,v in q.items()}; ny=lambda ro: qq[perm[ro]].pop(0); z.live([(ny(0),G,new) for _ in range(3)],0); z.live([(ny(1),G,new if c else old[1]) for _ in range(3)],0); O=z.out(); ok[k,c]=O[ny(0),G]==new and O[ny(1),G]==(new if c else old[1]) and O[ny(2),G]==(new if (c and k=='S') else old[2])
        rows.append([s,mix,dev,sep,gr,all(ok.values())]+[bool(ok[k,c]) for k in 'SE' for c in (1,0)])
    return rows
if __name__=='__main__':
    lo,n=int(sys.argv[1]),int(sys.argv[2]); devs=sys.argv[4].split('|') if len(sys.argv)>4 else ['FeFET (HZO)']
    R=sum(pool(one,[(s,mix,d) for d in devs for mix in range(4) for s in range(lo,lo+n)]),[])
    with open(sys.argv[3],'w') as f: f.write('seed,mix,dev,sep,graph,all,A,B,C,D\n'); [f.write(','.join(str(int(v)) if isinstance(v,(bool,np.bool_)) else str(v) for v in r)+'\n') for r in R]
