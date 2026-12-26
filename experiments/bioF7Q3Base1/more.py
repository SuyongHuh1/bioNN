import random,subprocess
from concurrent.futures import ThreadPoolExecutor
import itertools
parts=list(itertools.product(["0101","0011","0110"],repeat=2))
p=parts[1:]*2
random.Random(3751).shuffle(p)
def go(args):return subprocess.check_output(['./follow',*args],text=True)
if __name__=='__main__':
    with open('more.csv','x') as f,ThreadPoolExecutor(8) as pool:
        print('seed,task,table,probe,input,output,fwd,rev,dead',file=f)
        jobs=[(str(i),t,''.join(str(int(x)^int(y)) for x in a for y in b)) for i,(a,b) in enumerate(p,375100) for t in ['F120','F240','O60','O120','S120']]
        for out in pool.map(go,jobs):print(out,end='',file=f,flush=True)
