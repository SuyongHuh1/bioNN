import csv,subprocess,random,itertools,concurrent.futures
p=list(itertools.product(['0101','0011','0110'],repeat=2))[1:]*2
random.Random(385).shuffle(p)
jobs=[(r['seed'],r['table'],'Q') for r in csv.DictReader(open('../bioF7Q3Relay4/repeat.csv')) if r['arm']=='F11' and int(r['seed'])<384016]
jobs+=[(str(i),''.join(str(int(x)^int(y)) for x in a for y in b),k) for k in ['Q','QP','R19','R0','R26'] for i,(a,b) in enumerate(p,385000)]
def go(j):
    z=subprocess.check_output(['./'+j[2][0],*j],text=True)
    return ' '.join(j)+'\n'+z
with open('raw.txt','x') as f,concurrent.futures.ThreadPoolExecutor(8) as pool:
    for z in pool.map(go,jobs):print(z,end='',file=f,flush=True)
