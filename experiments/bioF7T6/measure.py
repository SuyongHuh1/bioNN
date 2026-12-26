import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
# python3 measure.py 실행파일 [저장할 파일]. 끝난 일은 저장할 파일.part에 남아 이어서 돈다
K=json.load(open('arms.json'));S=K['seeds'];out=sys.argv[2] if len(sys.argv)>2 else 'cases.csv';part=out+'.part'
done={tuple(l.split(',')[:2]) for l in open(part)} if os.path.exists(part) else set()
def go(j):
    s,c=j;r=subprocess.run([sys.argv[1],str(s)]+f"{K['common']} {K['circuits'][c]}".split(),capture_output=True,text=True,check=True)
    t=''.join(f'{c},{s},'+','.join(l.split(',')[1:8])+'\n' for l in r.stdout.splitlines() if l.split(',')[3] in('64','256'))
    d={}
    for l in r.stderr.splitlines():
        if l[:2]=='D,':q=l.split(',');d.setdefault((q[2],q[3]),[]).append([float(v) for v in q[4:10]])
    for (a,b),v in d.items():
        m=[sum(x[i] for x in v)/len(v) for i in range(6)];t+=f'{c},{s},{a},{b},256,cells,{m[4]:.4f},{m[3]+m[5]:.4f},0\n{c},{s},{a},{b},256,force,{m[1]:.4f},{m[0]+m[2]:.4f},0\n'
    with open(part,'a') as f:f.write(t)
J=[(s,c) for s in range(S[0],S[1]+1) for c in K['circuits'] if (c,str(s)) not in done]
with ThreadPoolExecutor(os.cpu_count()) as e:list(e.map(go,J))
open(out,'w').write('circuit,seed,wiring,task,limit,part,a,b,cells\n'+''.join(sorted(open(part))))
