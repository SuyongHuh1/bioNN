import itertools,random,subprocess
from concurrent.futures import ThreadPoolExecutor
p=list(itertools.product(['0101','0011','0110'],repeat=2))[1:]*2
random.Random(381).shuffle(p)
jobs=[(str(i),''.join(str(int(x)^int(y)) for x in a for y in b),arm) for i,(a,b) in enumerate(p,381000) for arm in 'ACWD']
def go(args):return subprocess.check_output(['./run',*args],text=True).splitlines()
if __name__=='__main__':
    with open('raw.csv','x') as s,ThreadPoolExecutor(8) as pool:
        print('seed,table,arm,r,b,a,rep,N,R,count,total,mt,wt,T,ft,wtm,TM,mi,wi,I,fi,wim,IM,mj,wj,J',file=s)
        for args,rows in zip(jobs,pool.map(go,jobs)):
            for line in rows:print(','.join(args)+','+line,file=s)
            s.flush()
