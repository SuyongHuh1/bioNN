import csv,numpy as np
def run(seed):
 g=np.random.default_rng(seed)
 target=g.choice([-1,1],(2,1000))
 s,l=g.choice([-1,1],(2,1000));base=l.copy()
 repeat=np.r_[g.random(200)<.25,np.zeros(100,bool)]
 X=g.choice([-1,1],(300,2,1000))
 X[repeat]=target
 rs=g.random((300,1000))<.25;rl=g.random((300,1000))<.05
 writes=0
 for i,(a,b) in enumerate(X):
  if s@a>=125:
   l[rl[i]]=b[rl[i]];writes+=1
  s[rs[i]]=a[rs[i]]
  base[rl[i]]=b[rl[i]]
  if i in (199,299):
   yield seed,i+1,repeat.sum(),writes,s@target[0]/1000,l@target[1]/1000,base@target[1]/1000
def sim(s):return list(run(s))
if __name__=='__main__':
 import multiprocessing as mp,sys
 with mp.Pool(4) as p,open(sys.argv[1],'x') as f:
  w=csv.writer(f);w.writerow('seed step occurrences writes STM gate all'.split())
  for rows in p.map(sim,range(37000,38000)):w.writerows(rows)
