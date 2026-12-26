import itertools,random,subprocess
from concurrent.futures import ThreadPoolExecutor
p=list(itertools.product(['0101','0011','0110'],repeat=2))[1:]*2
random.Random(378).shuffle(p)
jobs=[(str(i),''.join(str(int(x)^int(y)) for x in a for y in b),t,h) for i,(a,b) in enumerate(p,378000) for t,h in [('F','1'),('O','1'),('O','0.5'),('O','0.25')]]
def go(args):return subprocess.check_output(['./run',*args],text=True).splitlines()
if __name__=='__main__':
    with open('cells.csv','x') as m,open('scores.csv','x') as s,ThreadPoolExecutor(8) as pool:
        print('seed,table,task,rho,cell,F60,R60,F,R,'+','.join(q+k for q in 'fr' for k in 'early teach late pre0 pre1 delta0 delta1 own other hit miss'.split()),file=m)
        print('seed,table,task,rho,fwd,rev,burst',file=s)
        for args,(score,*rows) in zip(jobs,pool.map(go,jobs)):
            prefix=','.join(args)+','
            print(prefix+(',,1' if score=='burst' else score+',0'),file=s,flush=True)
            for row in rows:print(prefix+row+(','*11 if args[2]=='F' else ''),file=m)
