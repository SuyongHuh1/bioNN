import itertools,random,subprocess
from concurrent.futures import ThreadPoolExecutor
p=list(itertools.product(['0101','0011','0110'],repeat=2))[1:]*2
random.Random(380).shuffle(p)
jobs=[(str(i),''.join(str(int(x)^int(y)) for x in a for y in b),str(g),arm) for i,(a,b) in enumerate(p,380000) for g in [7,18] for arm in 'ACWD']
def go(args):return subprocess.check_output(['./run',*args],text=True).splitlines()
if __name__=='__main__':
    with open('raw.csv','x') as s,ThreadPoolExecutor(8) as pool:
        print('seed,table,gap,arm,r,b,a,initial,trained,normal,cut,d0,d1,d2,d3',file=s)
        for args,rows in zip(jobs,pool.map(go,jobs)):
            for line in rows:print(','.join(args)+','+line,file=s)
            s.flush()
