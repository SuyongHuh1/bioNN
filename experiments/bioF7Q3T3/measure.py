import json, subprocess, os
from concurrent.futures import ThreadPoolExecutor
base=json.load(open('Q3_arms.json'))['old']
def go(job):
    seed,mode=job
    cmd=f'./run {seed} MODE {mode} WD 3 NA 4 NB 4 SZ 48 NE 580 CAP 120 KN 1 {base}'
    if mode==9:cmd+=" SPD 1"
    if mode==10:cmd+=" TA 1 TB 24"
    return subprocess.check_output(cmd.split(),text=True)
with open('cases.csv','x') as f, ThreadPoolExecutor(int(os.getenv('JOBS','8'))) as pool:
    print('seed,arm,links,used,before,after,exchanges,palette,delivered,train,test,active,own,wrong,normal,wide,dead',file=f)
    for result in pool.map(go,[(s,m) for s in range(373000,373024) for m in range(11)]):
        f.write(result)
        f.flush()
