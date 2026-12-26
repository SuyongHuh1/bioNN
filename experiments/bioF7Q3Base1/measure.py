import itertools,random,subprocess,os
from concurrent.futures import ThreadPoolExecutor
p=list(itertools.product(['0101','0011','0110'],repeat=2))[1:]*2
random.Random(375).shuffle(p)
def jobs():
    for mode in ['one','core','edge','reverse','joint','chain']:
        for seed,(a,b) in enumerate(p,375000):
            yield str(seed),mode,''.join(str(int(x)^int(y)) for x in a for y in b)
def go(args):
    return subprocess.check_output(['./run',*args],text=True,env={k:v for k,v in os.environ.items() if k!='TRIAL'})
if __name__=='__main__':
    with open('cases.csv','x') as f,ThreadPoolExecutor(8) as pool:
        print('seed,task,table,probe,bits,path,close,gap,exc,fast,both,dead',file=f)
        for result in pool.map(go,jobs()):print(result,end='',file=f,flush=True)
