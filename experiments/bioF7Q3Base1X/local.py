import itertools,random,subprocess
from concurrent.futures import ThreadPoolExecutor
p=list(itertools.product(['0101','0011','0110'],repeat=2))[1:]*2
random.Random(377).shuffle(p)
jobs=[(str(i),''.join(str(int(x)^int(y)) for x in a for y in b),t,h) for i,(a,b) in enumerate(p,377000) for t in ['F','O'] for h in ['1','0.75','0.5','0.25']]
def go(args):return subprocess.check_output(['./local',*args],text=True).splitlines()
if __name__=='__main__':
    with open('mass.csv','x') as m,open('scores.csv','x') as s,ThreadPoolExecutor(8) as pool:
        print('seed,table,task,rho,'+','.join(a+str(i) for a in 'AB' for i in range(1,20))+',dead',file=m)
        print('seed,table,task,rho,gain,fwd,rev,dead',file=s)
        for args,(mass,*scores) in zip(jobs,pool.map(go,jobs)):
            prefix=','.join(args)+','
            print(prefix+mass,file=m,flush=True)
            for line in scores:print(prefix+line,file=s,flush=True)
