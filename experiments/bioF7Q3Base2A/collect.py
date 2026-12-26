import itertools,random,subprocess
from concurrent.futures import ThreadPoolExecutor
p=list(itertools.product(['0101','0011','0110'],repeat=2))[1:]*2
random.Random(379).shuffle(p)
jobs=[(str(i),''.join(str(int(x)^int(y)) for x in a for y in b),t,h) for i,(a,b) in enumerate(p,379000) for t in 'FO' for h in 'ABCD']
def go(args):return subprocess.check_output(['./run',*args],text=True).splitlines()
if __name__=='__main__':
    with open('scores.csv','x') as s,ThreadPoolExecutor(8) as pool:
        print('seed,table,task,arm,cut,count,mass,fwd,rev,status',file=s)
        for args,rows in zip(jobs,pool.map(go,jobs)):
            for line in rows:print(','.join(args)+','+line,file=s,flush=True)
