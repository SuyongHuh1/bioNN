import os,subprocess,json,random,itertools
from concurrent.futures import ThreadPoolExecutor
base=json.load(open('Q3_arms.json'))['old']
parts=list(itertools.product(['0101','0011','0110'],repeat=2))
schedule=parts[1:]*3
random.Random(374).shuffle(schedule)
def jobs():
    for seed,(a,b) in enumerate(schedule,374000):
        def xor(x,y):return ''.join(str(int(i)^int(j)) for i in x for j in y)
        answers=list('01'*8)
        random.Random(seed+801).shuffle(answers)
        for group,table in [('P',xor(*parts[0])),('X',xor(a,b)),('R',''.join(answers))]:
            configs=[('edge',1,0,0),('c1',1,0,0),('c37',37,0,0)]
            if group=='X':
                configs+=[('mix1',1,0,1),('mix37',37,0,1),('off7',37,7,0),('off113',37,113,0)]
                configs+=[('c'+str(k),k,0,0) for k in [7,19,73]]
            for arm,step,offset,inside in configs:
                yield seed,arm+group,table,step,offset,inside
def go(job):
    seed,arm,table,step,offset,inside=job
    cmd=f'./run {seed} MODE {int(not arm.startswith("edge"))} STRIDE {step} OFFSET {offset} INSIDE {inside} Y {int(table[::-1],2)} WD 3 NA 4 NB 4 SZ 48 NE 580 CAP 120 KN 1 {base}'
    return f'{arm},{table},'+subprocess.check_output(cmd.split(),text=True)
if __name__=='__main__':
    with open('cases.csv','x') as f, ThreadPoolExecutor(int(os.getenv('JOBS','8'))) as pool:
        print('arm,table,seed,links,used,palette,delivered,train,test,active,own,wrong,normal,wide,dead',file=f)
        for result in pool.map(go,jobs()):
            f.write(result)
            f.flush()
