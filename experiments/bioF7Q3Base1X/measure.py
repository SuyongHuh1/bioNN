import itertools,random,subprocess,os
from concurrent.futures import ThreadPoolExecutor
p=list(itertools.product(['0101','0011','0110'],repeat=2))[1:]*2
random.Random(376).shuffle(p)
jobs=[(str(i),''.join(str(int(x)^int(y)) for x in a for y in b)) for i,(a,b) in enumerate(p,376000)]
def go(args):return subprocess.check_output(['./run',*args],text=True)
if __name__=='__main__':
    with open('cases.csv','x') as f,ThreadPoolExecutor(8) as pool:
        print('seed,table,arm,reverse,weight,bits,first,second,a,b,overlap,other,margin,threshold,fast,dead',file=f)
        for result in pool.map(go,jobs):print(result,end='',file=f,flush=True)
