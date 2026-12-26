import subprocess,random,itertools,concurrent.futures,sys
from pathlib import Path
p=list(itertools.product(['0101','0011','0110'],repeat=2))[1:]*2
random.Random(386).shuffle(p)
branch=sys.argv[1]
arms='Q QP QL QD' if branch=='Q' else 'R19 RO RT RM RI RF01 RF10 RF00 RP01 RP10 RP00'
jobs=[(str(i),''.join(str(int(x)^int(y)) for x in a for y in b),k) for k in arms.split() for i,(a,b) in enumerate(p,386000)]
def go(j):
    z=subprocess.check_output(['./'+branch,*j],text=True)
    return ' '.join(j)+'\n'+z
with open(branch+'.txt','x') as f,concurrent.futures.ThreadPoolExecutor(8) as pool:
    for batch in (jobs[:16],jobs[16:]):
        for z in pool.map(go,batch):print(z,end="",file=f,flush=True)
