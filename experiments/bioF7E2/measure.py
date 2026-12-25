import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
# python3 measure.py 실행파일폴더. 폴더에 n1(F7-N1/u6), e1(F7-E1), e2(이 폴더)가 있어야 한다. 끝난 일은 건너뛴다
K=json.load(open('arms.json'));D=sys.argv[1]+'/';OUT=D+'cases_e2.txt';done=set()
if os.path.exists(OUT):done={tuple(l.split(',')[:3]) for l in open(OUT)}
def go(j):
    s,c,w=j;b,a=K['circuits'][c];o=subprocess.run([D+b,str(s)]+f"{K['worlds'][w]} {a} CAP 256".split(),capture_output=True,text=True,check=True).stdout
    with open(OUT,'a') as f:f.write(''.join(f'{s},{c},{w},{l}\n' for l in o.splitlines()))
J=[(s,c,w) for z in K['sets'] for s in range(z['seeds'][0],z['seeds'][1]+1) for c in z['circuits'] for w in z['worlds'] if (str(s),c,w) not in done]
with ThreadPoolExecutor(os.cpu_count()) as e:list(e.map(go,J))
rows=sorted(l.split(',') for l in open(OUT))
with open(sys.argv[2] if len(sys.argv)>2 else 'cases.csv','w') as f:
    f.write('circuit,world,seed,wiring,task,limit,part,a,b,rest\n')
    for r in rows:f.write(','.join([r[1],r[2]]+r[3:10])+',"'+','.join(r[10:]).strip()+'"\n')
