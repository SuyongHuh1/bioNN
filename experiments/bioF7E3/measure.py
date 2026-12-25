import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
# python3 measure.py 실행파일 [저장할 파일]
K=json.load(open('arms.json'));W={'order4':'XW 5 XM 4','wait26':'XW 1 XG 26'}
def go(j):
    s,w,a=j;r=subprocess.run([sys.argv[1],str(s)]+f'WD 9 {W[w]} CAP 256 {K[w][a]} DIAG 1'.split(),capture_output=True,text=True,check=True)
    z=[f'{w},{a},all,'+','.join(l.split(',')[:4]+l.split(',')[5:7])+',' for l in r.stdout.splitlines() if ',256,all,' in l]
    return z+[f'{w},{a},hear{l.split(",")[3]},'+','.join(l.split(',')[:3])+',256,'+','.join(l.split(',')[5:7])+','+l.split(',')[4] for l in r.stderr.splitlines()]
J=[(s,w,a) for s in range(K['seeds'][0],K['seeds'][1]+1) for w in W for a in K[w]]
with ThreadPoolExecutor(os.cpu_count()) as e:R=list(e.map(go,J))
with open(sys.argv[2] if len(sys.argv)>2 else 'cases.csv','w') as f:f.write('world,arm,part,seed,wiring,task,limit,x,y,groups\n'+''.join(l+'\n' for z in sorted(R) for l in z))
