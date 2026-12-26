import random,itertools,subprocess,concurrent.futures
p=list(itertools.product(['0101','0011','0110'],repeat=2))[1:]*2
random.Random(383).shuffle(p)
def go(job):
    seed,(a,b)=job
    table=''.join(str(int(x)^int(y)) for x in a for y in b)
    return subprocess.check_output(['./run',str(seed),table],text=True)
with open('cases.csv','x') as f,concurrent.futures.ThreadPoolExecutor(8) as pool:
    print('seed,table,arm,err,answers',file=f)
    for rows in pool.map(go,enumerate(p,383000)):
        print(rows,end='',file=f,flush=True)
