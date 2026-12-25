import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
# python3 measure.py 실행파일 [저장할 파일]. 끝난 일은 저장할 파일.part에 남아 이어서 돈다
K=json.load(open('arms.json'));S=K['seeds'];out=sys.argv[2] if len(sys.argv)>2 else 'cases.csv';part=out+'.part'
done={tuple(l.split(',')[i] for i in(0,1,2)) for l in open(part)} if os.path.exists(part) else set()
def go(j):
    s,c,w=j;o=subprocess.run([sys.argv[1],str(s)]+f"{K['worlds'][w]} {K['common']} {K['circuits'][c]} CAP 256".split(),capture_output=True,text=True,check=True).stdout
    t=''.join(f'{c},{w},'+','.join(l.split(',')[:7])+','+l.split(',')[7]+','+l.split(',')[-1]+'\n' for l in o.splitlines() if l.split(',')[3] in('64','256'))
    with open(part,'a') as f:f.write(t)
J=[(s,c,w) for s in range(S[0],S[1]+1) for c in K['circuits'] for w in(K['worlds'] if c=='mix' else K['ablation_worlds']) if (c,w,str(s)) not in done]
with ThreadPoolExecutor(os.cpu_count()) as e:list(e.map(go,J))
open(out,'w').write('circuit,world,seed,wiring,task,limit,part,a,b,cells,links\n'+''.join(sorted(open(part))))
